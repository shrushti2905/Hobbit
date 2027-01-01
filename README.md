# HOBBIT - Hobby & Activity Discovery Platform

HOBBIT helps users quickly find hobbies and activities that suit their interests, mood and free time. It is built with Python, Flask and MySQL, and can also send SMS reminders for activities.

## Milestones

| # | Module | Status |
|---|--------|--------|
| M1 | User & Interest Management | Done |
| M2 | Interactive Activity Discovery | Done |
| M3 | Personalized Recommendation | Done |
| M4 | Resource & User Engagement | Planned |

## Features

### M1 - User & Interest Management
- Profile page: name, age, bio, email, mobile
- Preferences: preferred time of day, indoor/outdoor, usual free time
- Interests: rate 10 activity categories (Not for me / A little / Like it / Love it)
- Hobbies: add and remove your own hobbies with a skill level

### M2 - Interactive Activity Discovery
- Discover page: pick what you feel like doing, your mood, the time you have and indoor/outdoor
- Shows activities that fit, best matches first, with a short "Why" for each
- Plan My Day: enter free minutes for morning, afternoon and evening and get a full day plan
  (high energy in the morning, calmer activities in the evening, no repeats)
- Activity page with a "Remind me to do this" button that opens a prefilled reminder

### M3 - Personalized Recommendation
- For You page: suggestions based on interests, hobbies, mood, free time and past activity
- Feedback on every activity: Save for later, Start now, Not for me, or I did it with a 1-5 rating
- Learns from feedback: liked categories move up, disliked ones move down, "Not for me" is hidden
- History page: what you did, total time, average rating and the categories you enjoy most

### Reminders

- User registration and login
- Create, edit and delete reminders
- Set reminder frequency in Minutes, Hours, Days, Weeks, Months or Years
- Automatic SMS sent to user's registered mobile number when reminder is due
- Background scheduler checks reminders every 30 seconds

## Tech Stack

- Python
- Flask
- MySQL
- Fast2SMS API (for SMS)

## Project Structure

```
Hobbit/
├── app.py                      - Flask web application and routes
├── scheduler.py                - Background reminder checker
├── sms.py                      - SMS sending via Fast2SMS
├── reminders.py                - Reminder database functions
├── connection.py               - MySQL database connection
├── database.sql                - Database setup script
├── database_m1_m2.sql          - M1 + M2 tables and activity data
├── database_m3.sql             - M3 table for activity history
├── user_profile.py             - M1: profile, interests, hobbies
├── activities.py               - M2: activity search and day planner
├── recommender.py              - M3: history, learning and recommendations
├── README.md
├── static/
│   └── style.css               - Stylesheet
└── templates/
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── create_reminder.html
    ├── edit_reminder.html
    ├── _nav.html               - Shared top menu
    ├── profile.html            - M1
    ├── interests.html          - M1
    ├── discover.html           - M2
    ├── plan.html               - M2
    ├── activity.html           - M2 + M3 feedback buttons
    ├── for_you.html            - M3
    └── history.html            - M3
```

## Setup Instructions

### 1. Install dependencies

```
pip install flask mysql-connector-python requests
```

### 2. Setup database

Open MySQL Workbench and run database.sql, then database_m1_m2.sql, then database_m3.sql

### 3. Add Fast2SMS API key

Open sms.py and paste your API key:

```
API_KEY = "your-fast2sms-api-key"
```

### 4. Run the application

```
python app.py
```

### 5. Run the scheduler in a separate terminal

```
python scheduler.py
```

### 6. Open browser

```
http://127.0.0.1:5000
```

## How It Works

1. Register and log in, then pick your interests and add your hobbies
2. Open Discover, choose your mood and free time, and get matching activities
3. Or open Plan My Day to get activities for your whole day
4. Mark activities as saved, done or "Not for me", then open For You for better suggestions
5. Click "Remind me to do this" on any activity to get an SMS reminder

### Reminders

1. User registers with username, password, email and mobile number
2. User creates a reminder with message, frequency and start/end date
3. Scheduler runs every 30 seconds and checks for due reminders
4. When a reminder is due, SMS is sent to user's registered mobile number
5. Reminder repeats as per set frequency until end date

## Team

- Shrushti - Backend and SMS Integration
- Komal - Registration feature and documentation
