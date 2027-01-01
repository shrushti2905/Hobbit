-- =========================================================
-- HOBBIT - Milestone M3
-- Run this AFTER database_m1_m2.sql (it only adds one table).
-- Safe to run more than once.
-- =========================================================
USE hobbit_db;

-- Every time a user opens, saves, starts, finishes or rejects an
-- activity we store a row here. Recommendations learn from these rows.
CREATE TABLE IF NOT EXISTS activity_interactions (
    interaction_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    activity_id INT NOT NULL,
    action VARCHAR(20) NOT NULL,       -- viewed / saved / started / completed / skipped
    rating INT NULL,                   -- 1 to 5, only for completed
    mood VARCHAR(20) NULL,             -- mood the user had picked, if any
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (activity_id) REFERENCES activities(activity_id) ON DELETE CASCADE
);
