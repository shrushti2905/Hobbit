"""
M3 - Personalized Recommendation Module

1. Saves what the user does with each activity (history).
2. Learns from that history which categories the user enjoys.
3. Scores every activity and returns the best ones, with reasons.
"""
import random

import activities
from connection import connect_db


# Buttons the user can press on an activity page
FEEDBACK_ACTIONS = ["saved", "started", "completed", "skipped"]

# How much each action tells us about the user's taste
ACTION_POINTS = {
    "viewed": 0.5,
    "saved": 2,
    "started": 2,
    "completed": 3,
    "skipped": -3,
}

# Extra points for the star rating given after finishing an activity
RATING_POINTS = {1: -5, 2: -4, 3: 0, 4: 2, 5: 4}

# A category can gain or lose at most this much from history,
# so one category never takes over the whole list
MAX_CATEGORY_POINTS = 8

# Only the latest actions count, so suggestions follow changing tastes
HISTORY_LIMIT = 100


# ---------------------------------------------------------
# Saving and reading history
# ---------------------------------------------------------

def record_view(user_id, activity_id, mood):
    """Saves a 'viewed' row, at most once per hour for the same activity."""

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT COUNT(*) FROM activity_interactions
        WHERE user_id=%s AND activity_id=%s AND action='viewed'
          AND created_at >= NOW() - INTERVAL 1 HOUR
        """,
        (user_id, activity_id)
    )

    if cursor.fetchone()[0] == 0:
        cursor.execute(
            """
            INSERT INTO activity_interactions (user_id, activity_id, action, mood)
            VALUES (%s, %s, 'viewed', %s)
            """,
            (user_id, activity_id, mood or None)
        )
        db.commit()

    cursor.close()
    db.close()


def record_feedback(user_id, activity_id, action, rating, mood):
    """
    Saves one of FEEDBACK_ACTIONS.

    saved / started / skipped describe where the activity stands now, so a
    new action replaces them. Completed rows are kept as the history.
    """
    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        """
        DELETE FROM activity_interactions
        WHERE user_id=%s AND activity_id=%s
          AND action IN ('saved', 'started', 'skipped')
        """,
        (user_id, activity_id)
    )

    cursor.execute(
        """
        INSERT INTO activity_interactions (user_id, activity_id, action, rating, mood)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (user_id, activity_id, action, rating, mood or None)
    )

    db.commit()
    cursor.close()
    db.close()


def get_history(user_id, limit=HISTORY_LIMIT):
    """Latest actions first."""

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT i.interaction_id, i.activity_id, a.name, a.category_id, c.name,
               i.action, i.rating, i.mood, i.created_at,
               i.created_at >= NOW() - INTERVAL 1 DAY,
               a.duration_minutes
        FROM activity_interactions i
        JOIN activities a ON a.activity_id = i.activity_id
        JOIN categories c ON c.category_id = a.category_id
        WHERE i.user_id=%s
        ORDER BY i.interaction_id DESC
        LIMIT %s
        """,
        (user_id, limit)
    )
    rows = cursor.fetchall()

    cursor.close()
    db.close()

    return [
        {
            "id": row[0],
            "activity_id": row[1],
            "activity": row[2],
            "category_id": row[3],
            "category": row[4],
            "action": row[5],
            "rating": row[6],
            "mood": row[7],
            "created_at": row[8],
            "is_recent": bool(row[9]),
            "minutes": row[10],
        }
        for row in rows
    ]


def delete_history_item(interaction_id, user_id):

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM activity_interactions WHERE interaction_id=%s AND user_id=%s",
        (interaction_id, user_id)
    )

    db.commit()
    cursor.close()
    db.close()


# ---------------------------------------------------------
# Learning
# ---------------------------------------------------------

def learn_from_history(history):
    """Turns history rows into simple facts used for scoring."""

    learned = {
        "category_points": {},      # {category_id: points from -8 to 8}
        "mood_categories": set(),   # (mood, category_id) the user enjoyed
        "status": {},               # {activity_id: saved / started / skipped}
        "best_rating": {},          # {activity_id: highest rating given}
        "low_rated": set(),         # activities whose latest rating was 1 or 2
        "done": set(),              # completed at least once
        "done_recently": set(),     # completed in the last 24 hours
    }
    points = learned["category_points"]
    latest_rating = {}

    for item in history:
        activity_id = item["activity_id"]
        category_id = item["category_id"]
        action = item["action"]
        rating = item["rating"]

        points[category_id] = (
            points.get(category_id, 0)
            + ACTION_POINTS.get(action, 0)
            + RATING_POINTS.get(rating, 0)
        )

        if action in ["saved", "started", "skipped"]:
            learned["status"].setdefault(activity_id, action)

        if action == "completed":
            learned["done"].add(activity_id)
            if item["is_recent"]:
                learned["done_recently"].add(activity_id)

            if rating:
                latest_rating.setdefault(activity_id, rating)     # newest row comes first
                best = learned["best_rating"].get(activity_id, 0)
                learned["best_rating"][activity_id] = max(best, rating)

            if rating and rating >= 4 and item["mood"]:
                learned["mood_categories"].add((item["mood"], category_id))

    for category_id, value in points.items():
        points[category_id] = max(-MAX_CATEGORY_POINTS, min(MAX_CATEGORY_POINTS, value))

    for activity_id, rating in latest_rating.items():
        if rating <= 2:
            learned["low_rated"].add(activity_id)

    return learned


# ---------------------------------------------------------
# Scoring
# ---------------------------------------------------------

def score_activity(activity, mood, interests, hobbies, learned):
    """
    Final score = M2 score (interests, mood, hobbies)
                + what we learned about the category
                + what we know about this exact activity
    """
    score, reasons = activities.match_score(activity, mood, interests, hobbies)

    activity_id = activity["id"]
    category_id = activity["category_id"]

    category_points = learned["category_points"].get(category_id, 0)
    score += category_points
    if category_points >= 3:
        reasons.append("you have been enjoying " + activity["category"])

    if mood and (mood, category_id) in learned["mood_categories"]:
        score += 3
        reasons.append("this helped before when you felt " + mood.lower())

    status = learned["status"].get(activity_id)
    if status == "saved":
        score += 3
        reasons.append("you saved this")
    elif status == "started":
        score += 3
        reasons.append("you started this")

    if activity_id in learned["low_rated"]:
        score -= 6
    elif learned["best_rating"].get(activity_id, 0) >= 4:
        score += 2
        reasons.append("you rated this highly")

    if activity_id not in learned["done"]:
        score += 1                                  # small push towards new things

    return score, reasons


def recommend(mood, minutes, location, interests, hobbies, history, limit=9):
    """
    Returns the best activities for this user.
    Activities marked "Not for me" are never shown, and activities
    finished in the last 24 hours take a break.
    """
    learned = learn_from_history(history)
    candidates = []

    for activity in activities.get_all_activities():
        if activity["minutes"] > minutes:
            continue
        if not activities.location_ok(activity, location):
            continue
        if learned["status"].get(activity["id"]) == "skipped":
            continue
        if activity["id"] in learned["done_recently"]:
            continue

        activity["score"], activity["reasons"] = score_activity(
            activity, mood, interests, hobbies, learned
        )
        candidates.append(activity)

    random.shuffle(candidates)                      # variety between equal scores
    candidates.sort(key=lambda a: a["score"], reverse=True)

    return candidates[:limit]


def get_insights(history):
    """Small summary shown at the top of the history page."""

    learned = learn_from_history(history)
    names = {item["category_id"]: item["category"] for item in history}
    completed = [item for item in history if item["action"] == "completed"]
    ratings = [item["rating"] for item in completed if item["rating"]]

    liked = [pair for pair in learned["category_points"].items() if pair[1] > 0]
    liked.sort(key=lambda pair: pair[1], reverse=True)

    return {
        "completed": len(completed),
        "minutes": sum(item["minutes"] for item in completed),
        "average_rating": round(sum(ratings) / len(ratings), 1) if ratings else None,
        "top_categories": [names[category_id] for category_id, value in liked[:3]],
    }
