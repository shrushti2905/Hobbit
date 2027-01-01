CREATE DATABASE IF NOT EXISTS hobbit_db;
USE hobbit_db;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password VARCHAR(50) NOT NULL,
    email VARCHAR(100),
    mobile_number VARCHAR(15)
);

-- Insert default users (skipped if already exist)
INSERT IGNORE INTO users (user_id, username, password, email, mobile_number)
VALUES
(1, 'KP', 'KP1', 'kp@gmail.com', '7558631296'),
(2, 'SP', 'SP1', 'sp@gmail.com', '9109572668'),
(3, 'AD', 'AD1', 'ad@gmail.com', '9764000630');

-- Reminders table
CREATE TABLE IF NOT EXISTS reminders (
    reminder_id    INT AUTO_INCREMENT PRIMARY KEY,
    user_id        INT NOT NULL,
    reminder_details VARCHAR(200) NOT NULL,
    frequency_number INT NOT NULL,
    frequency_unit VARCHAR(20) NOT NULL,
    from_date      DATETIME NOT NULL,
    to_date        DATETIME NOT NULL,
    next_run_at    DATETIME NOT NULL,
    last_sent_at   DATETIME NULL,
    status         VARCHAR(20) NOT NULL DEFAULT 'Active',
    confirmed      VARCHAR(5) NOT NULL DEFAULT 'No',
    confirmed_at   DATETIME NULL,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Add confirmed columns if table already exists (safe to run again)
ALTER TABLE reminders ADD COLUMN IF NOT EXISTS confirmed VARCHAR(5) NOT NULL DEFAULT 'No';
ALTER TABLE reminders ADD COLUMN IF NOT EXISTS confirmed_at DATETIME NULL;
