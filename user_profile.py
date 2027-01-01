"""
M1 - User & Interest Management

Functions to read and save a user's profile, preferences,
interests (categories) and hobbies.
"""
from connection import connect_db


TIME_OPTIONS = ["Any", "Morning", "Afternoon", "Evening"]
LOCATION_OPTIONS = ["Any", "Indoor", "Outdoor"]
SKILL_OPTIONS = ["Beginner", "Intermediate", "Expert"]


def get_categories():

    db = connect_db()
    cursor = db.cursor()

    cursor.execute("SELECT category_id, name, description FROM categories ORDER BY category_id")
    rows = cursor.fetchall()

    cursor.close()
    db.close()

    return rows


def get_profile(user_id):
    """Returns a dict with the user's profile. Creates a default row if missing."""

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT users.username, users.email, users.mobile_number,
               p.full_name, p.age, p.bio, p.preferred_time,
               p.preferred_location, p.usual_free_minutes
        FROM users
        LEFT JOIN user_profiles p ON p.user_id = users.user_id
        WHERE users.user_id=%s
        """,
        (user_id,)
    )
    row = cursor.fetchone()

    cursor.close()
    db.close()

    if not row:
        return None

    return {
        "username": row[0],
        "email": row[1] or "",
        "mobile": row[2] or "",
        "full_name": row[3] or "",
        "age": row[4] or "",
        "bio": row[5] or "",
        "preferred_time": row[6] or "Any",
        "preferred_location": row[7] or "Any",
        "usual_free_minutes": row[8] or 60,
    }


def save_profile(user_id, email, mobile, full_name, age, bio,
                 preferred_time, preferred_location, usual_free_minutes):

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE users SET email=%s, mobile_number=%s WHERE user_id=%s",
        (email, mobile, user_id)
    )

    cursor.execute(
        """
        INSERT INTO user_profiles
        (user_id, full_name, age, bio, preferred_time,
         preferred_location, usual_free_minutes)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            full_name=VALUES(full_name),
            age=VALUES(age),
            bio=VALUES(bio),
            preferred_time=VALUES(preferred_time),
            preferred_location=VALUES(preferred_location),
            usual_free_minutes=VALUES(usual_free_minutes)
        """,
        (user_id, full_name, age, bio, preferred_time,
         preferred_location, usual_free_minutes)
    )

    db.commit()
    cursor.close()
    db.close()


def get_interests(user_id):
    """Returns {category_id: interest_level} for the user."""

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        "SELECT category_id, interest_level FROM user_interests WHERE user_id=%s",
        (user_id,)
    )
    rows = cursor.fetchall()

    cursor.close()
    db.close()

    return {row[0]: row[1] for row in rows}


def save_interests(user_id, interests):
    """interests is a dict {category_id: level}. Level 0 means not interested."""

    db = connect_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM user_interests WHERE user_id=%s", (user_id,))

    for category_id, level in interests.items():
        if level > 0:
            cursor.execute(
                """
                INSERT INTO user_interests (user_id, category_id, interest_level)
                VALUES (%s, %s, %s)
                """,
                (user_id, category_id, level)
            )

    db.commit()
    cursor.close()
    db.close()


def get_hobbies(user_id):

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT hobby_id, hobby_name, skill_level
        FROM user_hobbies
        WHERE user_id=%s
        ORDER BY hobby_name
        """,
        (user_id,)
    )
    rows = cursor.fetchall()

    cursor.close()
    db.close()

    return rows


def add_hobby(user_id, hobby_name, skill_level):

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO user_hobbies (user_id, hobby_name, skill_level) VALUES (%s, %s, %s)",
        (user_id, hobby_name, skill_level)
    )

    db.commit()
    cursor.close()
    db.close()


def delete_hobby(hobby_id, user_id):

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM user_hobbies WHERE hobby_id=%s AND user_id=%s",
        (hobby_id, user_id)
    )

    db.commit()
    cursor.close()
    db.close()
