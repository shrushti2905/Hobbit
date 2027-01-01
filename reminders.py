from connection import connect_db


def add_reminder(user_id, details, number, unit, start, end):
    db = connect_db()
    cursor = db.cursor()

    sql = """
    INSERT INTO reminders
    (user_id, reminder_details, frequency_number,
     frequency_unit, from_date, to_date, next_run_at, status)
    VALUES (%s, %s, %s, %s, %s, %s, %s, 'Active')
    """

    cursor.execute(sql, (user_id, details, number, unit, start, end, start))
    db.commit()
    cursor.close()
    db.close()


def delete_reminder(reminder_id, user_id):
    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM reminders WHERE reminder_id=%s AND user_id=%s",
        (reminder_id, user_id)
    )
    db.commit()
    cursor.close()
    db.close()


def edit_reminder(reminder_id, user_id, details, number, unit, start, end):
    db = connect_db()
    cursor = db.cursor()

    sql = """
    UPDATE reminders
    SET reminder_details=%s,
        frequency_number=%s,
        frequency_unit=%s,
        from_date=%s,
        to_date=%s,
        next_run_at=%s,
        status='Active'
    WHERE reminder_id=%s AND user_id=%s
    """

    cursor.execute(sql, (details, number, unit, start, end, start, reminder_id, user_id))
    db.commit()
    cursor.close()
    db.close()


def toggle_status(reminder_id, user_id):
    # Switch between Active and Inactive
    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        "SELECT status FROM reminders WHERE reminder_id=%s AND user_id=%s",
        (reminder_id, user_id)
    )
    row = cursor.fetchone()

    if row:
        new_status = 'Inactive' if row[0] == 'Active' else 'Active'
        cursor.execute(
            "UPDATE reminders SET status=%s WHERE reminder_id=%s AND user_id=%s",
            (new_status, reminder_id, user_id)
        )
        db.commit()

    cursor.close()
    db.close()


def confirm_reminder(reminder_id, user_id):
    # Mark reminder as confirmed with current timestamp
    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        """
        UPDATE reminders
        SET confirmed='Yes', confirmed_at=NOW()
        WHERE reminder_id=%s AND user_id=%s
        """,
        (reminder_id, user_id)
    )
    db.commit()
    cursor.close()
    db.close()
