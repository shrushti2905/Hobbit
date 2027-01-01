CREATE DATABASE IF NOT EXISTS hobbit_db;
USE hobbit_db;

CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY,
    username VARCHAR(50) NOT NULL,
    password VARCHAR(50) NOT NULL,
    email VARCHAR(100),
    mobile_number VARCHAR(15)
);

INSERT IGNORE INTO users
(user_id, username, password, email, mobile_number)
VALUES
(1, 'KP', 'KP1', 'kp@gmail.com', '7558631296'),
(2, 'SP', 'SP1', 'sp@gmail.com', '9109572668'),
(3, 'AD', 'AD1', 'ad@gmail.com', '9823193460');

CREATE TABLE IF NOT EXISTS reminders (
    reminder_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    reminder_details VARCHAR(200) NOT NULL,
    frequency_number INT NOT NULL,
    frequency_unit VARCHAR(20) NOT NULL,
    from_date DATETIME NOT NULL,
    to_date DATETIME NOT NULL,
    next_run_at DATETIME NOT NULL,
    last_sent_at DATETIME NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Active',
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
select *from reminders;
select *from users;

INSERT INTO users (user_id, username, password, email, mobile_number)
VALUES (4, 'LV', 'LV1', 'lv@gmail.com', '8154844545');

update users set mobile_number='7558631296' where user_id=1;

select * from users where username='AD';

update users set mobile_number='9764000630' where user_id=3;
commit;

SET FOREIGN_KEY_CHECKS=0;
ALTER TABLE users MODIFY user_id INT NOT NULL AUTO_INCREMENT;
SET FOREIGN_KEY_CHECKS=1;


