import time
import calendar
from datetime import datetime, timedelta

from connection import connect_db
from sms import send_sms


def next_time(old_time, number, unit):

    if unit == "Minutes":
        return old_time + timedelta(minutes=number)

    elif unit == "Hours":
        return old_time + timedelta(hours=number)

    elif unit == "Days":
        return old_time + timedelta(days=number)

    elif unit == "Weeks":
        return old_time + timedelta(weeks=number)

    elif unit == "Months" or unit == "Years":

        if unit == "Years":
            number = number * 12

        month = old_time.month - 1 + number
        year = old_time.year + month // 12
        month = month % 12 + 1
        day = min(old_time.day, calendar.monthrange(year, month)[1])

        return old_time.replace(year=year, month=month, day=day)

    return None


def check_reminders():

    db = connect_db()
    cursor = db.cursor()

    sql = """
    SELECT reminders.reminder_id,
           reminders.reminder_details,
           reminders.frequency_number,
           reminders.frequency_unit,
           reminders.next_run_at,
           reminders.to_date,
           users.mobile_number
    FROM reminders
    JOIN users ON reminders.user_id = users.user_id
    WHERE reminders.status = 'Active'
      AND reminders.next_run_at <= NOW()
    """

    cursor.execute(sql)
    records = cursor.fetchall()

    for row in records:

        reminder_id = row[0]
        details = row[1]
        number = row[2]
        unit = row[3]
        old_time = row[4]
        end_time = row[5]
        mobile = row[6]

        current_time = datetime.now()

        if current_time > end_time:
            cursor.execute(
                "UPDATE reminders SET status='Inactive' WHERE reminder_id=%s",
                (reminder_id,)
            )
            db.commit()
            print("Reminder", reminder_id, "is now Inactive.")
            continue

        if not mobile:
            print("Reminder", reminder_id, "skipped: user has no mobile number.")
            continue

        print("Sending SMS to", mobile, "for reminder", reminder_id)
        sent = send_sms(mobile, details)

        if sent:
            new_time = next_time(old_time, number, unit)

            if new_time is not None and new_time <= end_time:
                cursor.execute(
                    """
                    UPDATE reminders
                    SET next_run_at=%s, last_sent_at=NOW()
                    WHERE reminder_id=%s
                    """,
                    (new_time, reminder_id)
                )
            else:
                cursor.execute(
                    """
                    UPDATE reminders
                    SET status='Inactive', last_sent_at=NOW()
                    WHERE reminder_id=%s
                    """,
                    (reminder_id,)
                )

            db.commit()
            print("Reminder", reminder_id, "SMS request successful.")

        else:
            retry_time = current_time + timedelta(minutes=1)
            cursor.execute(
                """
                UPDATE reminders
                SET next_run_at=%s
                WHERE reminder_id=%s
                """,
                (retry_time, reminder_id)
            )
            db.commit()
            print("Reminder", reminder_id, "SMS failed. Will retry in one minute.")

    cursor.close()
    db.close()


if __name__ == "__main__":

    print("HOBBIT Reminder Scheduler Started.")

    while True:
        try:
            check_reminders()
        except Exception as error:
            print("Scheduler Error:", error)

        time.sleep(30)
