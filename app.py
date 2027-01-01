from datetime import datetime

from flask import Flask, render_template, request, redirect, session
from connection import connect_db
from reminders import add_reminder, delete_reminder, edit_reminder
import user_profile
import activities
import recommender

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

    has_interests = len(user_profile.get_interests(session["user_id"])) > 0

    return render_template(
        "dashboard.html",
        records=records,
        username=session["username"],
        has_interests=has_interests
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


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"].strip()
        email = request.form["email"].strip()
        mobile = request.form["mobile"].strip()

        if not username or not password or not email or not mobile:
            return render_template("register.html", error="All fields are required.")

        if len(mobile) != 10 or not mobile.isdigit():
            return render_template("register.html", error="Enter a valid 10-digit mobile number.")

        db = connect_db()
        cursor = db.cursor()

        cursor.execute("SELECT user_id FROM users WHERE username=%s", (username,))
        existing = cursor.fetchone()

        if existing:
            cursor.close()
            db.close()
            return render_template("register.html", error="Username already taken.")

        cursor.execute(
            "INSERT INTO users (username, password, email, mobile_number) VALUES (%s, %s, %s, %s)",
            (username, password, email, mobile)
        )
        db.commit()
        cursor.close()
        db.close()

        return redirect("/")

    return render_template("register.html")


@app.route("/logout")
def logout():

    session.clear()
    return redirect("/")


# =========================================================
# M1 - User & Interest Management
# =========================================================

@app.route("/profile", methods=["GET", "POST"])
def profile():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    error = None
    message = None

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        mobile = request.form.get("mobile", "").strip()
        full_name = request.form.get("full_name", "").strip()
        age_text = request.form.get("age", "").strip()
        bio = request.form.get("bio", "").strip()
        preferred_time = request.form.get("preferred_time", "Any")
        preferred_location = request.form.get("preferred_location", "Any")
        free_text = request.form.get("usual_free_minutes", "60")

        age = None
        try:
            if age_text:
                age = int(age_text)
            usual_free_minutes = int(free_text)
        except ValueError:
            usual_free_minutes = 0
            error = "Age and free time must be numbers."

        if error:
            pass
        elif not email:
            error = "Email is required."
        elif len(mobile) != 10 or not mobile.isdigit():
            error = "Enter a valid 10-digit mobile number."
        elif age is not None and (age < 5 or age > 120):
            error = "Please enter a valid age."
        elif len(full_name) > 100 or len(bio) > 300:
            error = "Name must be under 100 and bio under 300 characters."
        elif preferred_time not in user_profile.TIME_OPTIONS:
            error = "Please select a valid preferred time."
        elif preferred_location not in user_profile.LOCATION_OPTIONS:
            error = "Please select a valid preferred place."
        elif usual_free_minutes < 5 or usual_free_minutes > 720:
            error = "Free time must be between 5 and 720 minutes."
        else:
            user_profile.save_profile(
                user_id, email, mobile, full_name, age, bio,
                preferred_time, preferred_location, usual_free_minutes
            )
            message = "Profile saved."

    return render_template(
        "profile.html",
        profile=user_profile.get_profile(user_id),
        hobbies=user_profile.get_hobbies(user_id),
        time_options=user_profile.TIME_OPTIONS,
        location_options=user_profile.LOCATION_OPTIONS,
        skill_options=user_profile.SKILL_OPTIONS,
        username=session["username"],
        error=error,
        message=message
    )


@app.route("/interests", methods=["GET", "POST"])
def interests():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    categories = user_profile.get_categories()
    message = None

    if request.method == "POST":
        chosen = {}
        for category in categories:
            value = request.form.get("level_" + str(category[0]), "0")
            level = int(value) if value in ["0", "1", "2", "3"] else 0
            chosen[category[0]] = level

        user_profile.save_interests(user_id, chosen)
        message = "Interests saved."

    return render_template(
        "interests.html",
        categories=categories,
        levels=user_profile.get_interests(user_id),
        username=session["username"],
        message=message
    )


@app.route("/hobbies/add", methods=["POST"])
def hobby_add():

    if "user_id" not in session:
        return redirect("/")

    name = request.form.get("hobby_name", "").strip()
    skill = request.form.get("skill_level", "Beginner")

    if name and len(name) <= 60 and skill in user_profile.SKILL_OPTIONS:
        user_profile.add_hobby(session["user_id"], name, skill)

    return redirect("/profile")


@app.route("/hobbies/delete/<int:hobby_id>", methods=["POST"])
def hobby_delete(hobby_id):

    if "user_id" not in session:
        return redirect("/")

    user_profile.delete_hobby(hobby_id, session["user_id"])
    return redirect("/profile")


# =========================================================
# M2 - Interactive Activity Discovery
# =========================================================

def user_context(user_id):
    """Interests, hobby names and profile used by discovery."""
    interest_levels = user_profile.get_interests(user_id)
    hobby_names = [h[1] for h in user_profile.get_hobbies(user_id)]
    prof = user_profile.get_profile(user_id)
    return interest_levels, hobby_names, prof


@app.route("/discover")
def discover():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    interest_levels, hobby_names, prof = user_context(user_id)

    # Defaults come from the user's profile
    feel_like = request.args.get("feel_like", "0")
    mood = request.args.get("mood", "")
    minutes = request.args.get("minutes", str(prof["usual_free_minutes"]))
    location = request.args.get("location", prof["preferred_location"])

    try:
        feel_like = int(feel_like)
        minutes = int(minutes)
    except ValueError:
        feel_like, minutes = 0, 60

    if mood not in activities.MOODS:
        mood = ""
    if location not in user_profile.LOCATION_OPTIONS:
        location = "Any"
    minutes = max(5, min(minutes, 720))

    results = None
    note = ""
    if "search" in request.args:
        results, note = activities.find_activities(
            feel_like, mood, minutes, location, interest_levels, hobby_names
        )

    return render_template(
        "discover.html",
        categories=user_profile.get_categories(),
        moods=activities.MOODS,
        time_choices=activities.TIME_CHOICES,
        location_options=user_profile.LOCATION_OPTIONS,
        feel_like=feel_like,
        mood=mood,
        minutes=minutes,
        location=location,
        results=results,
        note=note,
        username=session["username"]
    )


# Shown on the activity page after a feedback button is pressed (M3)
FEEDBACK_MESSAGES = {
    "saved": "Saved. You will see it higher in your For You list.",
    "started": "Enjoy! Come back and mark it done when you finish.",
    "completed": "Well done! We will use this to improve your suggestions.",
    "skipped": "Got it. We will not suggest this one again.",
}


@app.route("/activity/<int:activity_id>")
def activity_detail(activity_id):

    if "user_id" not in session:
        return redirect("/")

    activity = activities.get_activity(activity_id)
    if not activity:
        return redirect("/discover")

    user_id = session["user_id"]
    mood = request.args.get("mood", "")
    if mood not in activities.MOODS:
        mood = ""

    # M3: remember that the user looked at this activity
    recommender.record_view(user_id, activity_id, mood)
    learned = recommender.learn_from_history(recommender.get_history(user_id))

    return render_template(
        "activity.html",
        activity=activity,
        mood=mood,
        status=learned["status"].get(activity_id, ""),
        is_done=activity_id in learned["done"],
        message=FEEDBACK_MESSAGES.get(request.args.get("done", "")),
        username=session["username"]
    )


@app.route("/plan")
def plan():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    interest_levels, hobby_names, prof = user_context(user_id)

    mood = request.args.get("mood", "")
    location = request.args.get("location", prof["preferred_location"])
    if mood not in activities.MOODS:
        mood = ""
    if location not in user_profile.LOCATION_OPTIONS:
        location = "Any"

    blocks = {}
    for part in ["Morning", "Afternoon", "Evening"]:
        try:
            blocks[part] = max(0, min(int(request.args.get(part.lower(), "0")), 360))
        except ValueError:
            blocks[part] = 0

    day_plan = None
    error = None
    if "make_plan" in request.args:
        if sum(blocks.values()) == 0:
            error = "Tell us how much free time you have in at least one part of the day."
        else:
            day_plan = activities.plan_day(
                blocks, mood, location, interest_levels, hobby_names
            )

    return render_template(
        "plan.html",
        moods=activities.MOODS,
        location_options=user_profile.LOCATION_OPTIONS,
        mood=mood,
        location=location,
        blocks=blocks,
        day_plan=day_plan,
        error=error,
        username=session["username"]
    )


# =========================================================
# M3 - Personalized Recommendation
# =========================================================

@app.route("/for-you")
def for_you():

    if "user_id" not in session:
        return redirect("/")

    user_id = session["user_id"]
    interest_levels, hobby_names, prof = user_context(user_id)

    mood = request.args.get("mood", "")
    location = request.args.get("location", prof["preferred_location"])
    try:
        minutes = int(request.args.get("minutes", prof["usual_free_minutes"]))
    except ValueError:
        minutes = 60

    if mood not in activities.MOODS:
        mood = ""
    if location not in user_profile.LOCATION_OPTIONS:
        location = "Any"
    minutes = max(5, min(minutes, 720))

    history = recommender.get_history(user_id)
    results = recommender.recommend(
        mood, minutes, location, interest_levels, hobby_names, history
    )

    return render_template(
        "for_you.html",
        moods=activities.MOODS,
        time_choices=activities.TIME_CHOICES,
        location_options=user_profile.LOCATION_OPTIONS,
        mood=mood,
        minutes=minutes,
        location=location,
        results=results,
        has_interests=len(interest_levels) > 0,
        has_history=len(history) > 0,
        username=session["username"]
    )


@app.route("/activity/<int:activity_id>/feedback", methods=["POST"])
def activity_feedback(activity_id):

    if "user_id" not in session:
        return redirect("/")

    if not activities.get_activity(activity_id):
        return redirect("/discover")

    action = request.form.get("action", "")
    mood = request.form.get("mood", "")
    rating_text = request.form.get("rating", "")

    if action not in recommender.FEEDBACK_ACTIONS:
        return redirect("/activity/" + str(activity_id))
    if mood not in activities.MOODS:
        mood = ""

    rating = None
    if action == "completed" and rating_text in ["1", "2", "3", "4", "5"]:
        rating = int(rating_text)

    recommender.record_feedback(session["user_id"], activity_id, action, rating, mood)

    return redirect(
        "/activity/" + str(activity_id) + "?done=" + action + "&mood=" + mood
    )


@app.route("/history")
def history():

    if "user_id" not in session:
        return redirect("/")

    items = recommender.get_history(session["user_id"])

    return render_template(
        "history.html",
        items=items,
        insights=recommender.get_insights(items),
        username=session["username"]
    )


@app.route("/history/delete/<int:interaction_id>", methods=["POST"])
def history_delete(interaction_id):

    if "user_id" not in session:
        return redirect("/")

    recommender.delete_history_item(interaction_id, session["user_id"])
    return redirect("/history")


if __name__ == "__main__":
    app.run(debug=True)
