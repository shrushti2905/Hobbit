from datetime import datetime

from flask import Flask, render_template, request, redirect, session
from connection import connect_db
from reminders import add_reminder, delete_reminder, edit_reminder

app = Flask(__name__)
app.secret_key = "change_this_secret_key"


@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        db = connect_db()
        cursor = db.cursor()

        sql = """
        SELECT user_id, username
        FROM users
        WHERE username=%s AND password=%s
        """

        cursor.execute(sql, (username, password))
        user = cursor.fetchone()

        cursor.close()
        db.close()

        if user:
            session["user_id"] = user[0]
            session["username"] = user[1]
            return redirect("/dashboard")

        return render_template(
            "login.html",
            error="Invalid Username or Password"
        )

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:
        return redirect("/")

    db = connect_db()
    cursor = db.cursor()

    sql = """
    SELECT reminder_id, user_id, reminder_details,
           frequency_number, frequency_unit,
           from_date, to_date, next_run_at,
           last_sent_at, status
    FROM reminders
    WHERE user_id=%s
    ORDER BY reminder_id DESC
    """

    cursor.execute(sql, (session["user_id"],))
    records = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template(
        "dashboard.html",
        records=records,
        username=session["username"]
    )


@app.route("/create", methods=["GET", "POST"])
def create():

    if "user_id" not in session:
        return redirect("/")

    if request.method == "POST":

        details = request.form["details"].strip()
        number = request.form["number"]
        unit = request.form["unit"]
        start_text = request.form["start"]
        end_text = request.form["end"]

        allowed_units = [
            "Minutes", "Hours", "Days",
            "Weeks", "Months", "Years"
        ]

        try:
            number = int(number)
            start = datetime.strptime(start_text, "%Y-%m-%dT%H:%M")
            end = datetime.strptime(end_text, "%Y-%m-%dT%H:%M")
        except (ValueError, TypeError):
            return render_template(
                "create_reminder.html",
                error="Please enter valid values."
            )

        if not details or len(details) > 200:
            error = "Reminder details must be between 1 and 200 characters."
        elif number <= 0:
            error = "Frequency number must be greater than zero."
        elif unit not in allowed_units:
            error = "Please select a valid frequency unit."
        elif start > end:
            error = "End date and time must be after the start date and time."
        else:
            add_reminder(
                session["user_id"],
                details,
                number,
                unit,
                start,
                end
            )
            return redirect("/dashboard")

        return render_template("create_reminder.html", error=error)

    return render_template("create_reminder.html")


@app.route("/delete/<int:reminder_id>", methods=["POST"])
def delete(reminder_id):

    if "user_id" not in session:
        return redirect("/")

    delete_reminder(reminder_id, session["user_id"])
    return redirect("/dashboard")


@app.route("/edit/<int:reminder_id>", methods=["GET", "POST"])
def edit(reminder_id):

    if "user_id" not in session:
        return redirect("/")

    if request.method == "POST":
        details = request.form["details"].strip()
        number = request.form["number"]
        unit = request.form["unit"]
        start_text = request.form["start"]
        end_text = request.form["end"]

        allowed_units = [
            "Minutes", "Hours", "Days",
            "Weeks", "Months", "Years"
        ]

        try:
            number = int(number)
            start = datetime.strptime(start_text, "%Y-%m-%dT%H:%M")
            end = datetime.strptime(end_text, "%Y-%m-%dT%H:%M")
        except (ValueError, TypeError):
            return render_template("edit_reminder.html", error="Please enter valid values.")

        if not details or len(details) > 200:
            error = "Reminder details must be between 1 and 200 characters."
        elif number <= 0:
            error = "Frequency number must be greater than zero."
        elif unit not in allowed_units:
            error = "Please select a valid frequency unit."
        elif start > end:
            error = "End date must be after start date."
        else:
            edit_reminder(reminder_id, session["user_id"], details, number, unit, start, end)
            return redirect("/dashboard")

        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM reminders WHERE reminder_id=%s AND user_id=%s", (reminder_id, session["user_id"]))
        reminder = cursor.fetchone()
        cursor.close()
        db.close()
        return render_template("edit_reminder.html", reminder=reminder, error=error)

    db = connect_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM reminders WHERE reminder_id=%s AND user_id=%s", (reminder_id, session["user_id"]))
    reminder = cursor.fetchone()
    cursor.close()
    db.close()

    if not reminder:
        return redirect("/dashboard")

    return render_template("edit_reminder.html", reminder=reminder)


@app.route("/logout")
def logout():

    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
