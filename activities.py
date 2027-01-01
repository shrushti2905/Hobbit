"""
M2 - Interactive Activity Discovery

The user picks what they feel like doing, their mood and how much
time they have. We return suitable activities, or plan their whole day.
"""
import random

from connection import connect_db


MOODS = ["Happy", "Calm", "Energetic", "Bored", "Stressed", "Tired", "Sad"]

TIME_CHOICES = [5, 10, 15, 20, 30, 45, 60, 90, 120, 180]

# Which energy level suits each part of the day (higher = better fit)
ENERGY_FIT = {
    "Morning":   {"High": 2, "Medium": 1, "Low": 0},
    "Afternoon": {"High": 1, "Medium": 2, "Low": 1},
    "Evening":   {"High": 0, "Medium": 1, "Low": 2},
}


def row_to_activity(row):
    return {
        "id": row[0],
        "name": row[1],
        "category_id": row[2],
        "category": row[3],
        "description": row[4],
        "minutes": row[5],
        "energy": row[6],
        "moods": [m.strip() for m in row[7].split(",") if m.strip()],
        "location": row[8],
    }


def get_all_activities():

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT a.activity_id, a.name, a.category_id, c.name, a.description,
               a.duration_minutes, a.energy_level, a.moods, a.location
        FROM activities a
        JOIN categories c ON c.category_id = a.category_id
        ORDER BY a.activity_id
        """
    )
    rows = cursor.fetchall()

    cursor.close()
    db.close()

    return [row_to_activity(row) for row in rows]


def get_activity(activity_id):

    db = connect_db()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT a.activity_id, a.name, a.category_id, c.name, a.description,
               a.duration_minutes, a.energy_level, a.moods, a.location
        FROM activities a
        JOIN categories c ON c.category_id = a.category_id
        WHERE a.activity_id=%s
        """,
        (activity_id,)
    )
    row = cursor.fetchone()

    cursor.close()
    db.close()

    return row_to_activity(row) if row else None


def location_ok(activity, location):
    """'Any' on either side always matches."""
    if location == "Any" or activity["location"] == "Any":
        return True
    return activity["location"] == location


def match_score(activity, mood, interests, hobbies):
    """
    Simple score to put the best matches first.
    interests = {category_id: level 1..3}, hobbies = list of hobby names.
    """
    score = 0
    reasons = []

    if mood and mood in activity["moods"]:
        score += 3
        reasons.append("good when you feel " + mood.lower())

    level = interests.get(activity["category_id"], 0)
    if level:
        score += level * 2
        reasons.append("you like " + activity["category"])

    text = (activity["name"] + " " + activity["description"]).lower()
    for hobby in hobbies:
        if hobby.lower() in text:
            score += 2
            reasons.append("matches your hobby " + hobby)
            break

    return score, reasons


def find_activities(feel_like, mood, minutes, location, interests, hobbies, limit=12):
    """
    feel_like: category_id, or 0 for "anything"
    mood: one of MOODS, or "" for any mood
    minutes: how much time the user has
    location: Any / Indoor / Outdoor

    Returns (list of activities, note). Activities that fit the mood come
    first; if none fit the mood we still show activities that fit the time.
    """
    candidates = []

    for activity in get_all_activities():
        if activity["minutes"] > minutes:
            continue
        if feel_like and activity["category_id"] != feel_like:
            continue
        if not location_ok(activity, location):
            continue
        candidates.append(activity)

    note = ""
    if mood:
        mood_matches = [a for a in candidates if mood in a["moods"]]
        if mood_matches:
            candidates = mood_matches
        elif candidates:
            note = "Nothing matched your mood exactly, so here is what fits your time."

    for activity in candidates:
        activity["score"], activity["reasons"] = match_score(activity, mood, interests, hobbies)

    random.shuffle(candidates)                      # variety between equal scores
    candidates.sort(key=lambda a: a["score"], reverse=True)

    return candidates[:limit], note


def plan_day(blocks, mood, location, interests, hobbies):
    """
    blocks: {"Morning": minutes, "Afternoon": minutes, "Evening": minutes}

    Fills each part of the day with up to 3 activities that fit the free
    time, suit that time of day, and do not repeat an activity or a
    category in the same part of the day.
    """
    all_activities = [a for a in get_all_activities() if location_ok(a, location)]

    for activity in all_activities:
        activity["score"], activity["reasons"] = match_score(activity, mood, interests, hobbies)

    used_ids = set()
    plan = []

    for part in ["Morning", "Afternoon", "Evening"]:
        free = blocks.get(part, 0)
        if free <= 0:
            continue

        ranked = list(all_activities)
        random.shuffle(ranked)
        ranked.sort(
            key=lambda a: a["score"] + ENERGY_FIT[part][a["energy"]],
            reverse=True
        )

        chosen = []
        used_categories = set()
        remaining = free

        for activity in ranked:
            if len(chosen) == 3:
                break
            if activity["id"] in used_ids:
                continue
            if activity["category_id"] in used_categories:
                continue
            if activity["minutes"] > remaining:
                continue

            chosen.append(activity)
            used_ids.add(activity["id"])
            used_categories.add(activity["category_id"])
            remaining -= activity["minutes"]

        plan.append({
            "part": part,
            "free": free,
            "activities": chosen,
            "left_over": remaining,
        })

    return plan
