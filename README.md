# HOBBIT - Reminder Management System

HOBBIT is a web-based reminder management system built with Python and Flask. It sends automatic SMS notifications to users when their reminders are due.

## Features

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
├── README.md
├── static/
│   └── style.css               - Stylesheet
└── templates/
    ├── login.html
    ├── register.html
    ├── dashboard.html
    ├── create_reminder.html
    └── edit_reminder.html
```

## Setup Instructions

### 1. Install dependencies

```
pip install flask mysql-connector-python requests
```

### 2. Setup database

Open MySQL Workbench and run database.sql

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

1. User registers with username, password, email and mobile number
2. User creates a reminder with message, frequency and start/end date
3. Scheduler runs every 30 seconds and checks for due reminders
4. When a reminder is due, SMS is sent to user's registered mobile number
5. Reminder repeats as per set frequency until end date

## Team

- Shrushti - Backend and SMS Integration
- Komal - Registration feature and documentation
