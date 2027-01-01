-- =========================================================
-- HOBBIT - Milestones M1 and M2
-- Run this AFTER database.sql (it only adds new tables).
-- Safe to run more than once.
-- =========================================================
USE hobbit_db;

-- ---------------------------------------------------------
-- M1: User & Interest Management
-- ---------------------------------------------------------

-- Activity categories (used as "interests")
CREATE TABLE IF NOT EXISTS categories (
    category_id INT PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    description VARCHAR(200)
);

-- Extra profile details + preferences for each user
CREATE TABLE IF NOT EXISTS user_profiles (
    user_id INT PRIMARY KEY,
    full_name VARCHAR(100),
    age INT,
    bio VARCHAR(300),
    preferred_time VARCHAR(20) DEFAULT 'Any',        -- Morning / Afternoon / Evening / Any
    preferred_location VARCHAR(20) DEFAULT 'Any',    -- Indoor / Outdoor / Any
    usual_free_minutes INT DEFAULT 60,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- Which categories a user likes, and how much (1 = a little, 3 = a lot)
CREATE TABLE IF NOT EXISTS user_interests (
    user_id INT NOT NULL,
    category_id INT NOT NULL,
    interest_level INT NOT NULL DEFAULT 2,
    PRIMARY KEY (user_id, category_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- Hobbies the user already has (free text, e.g. "Guitar")
CREATE TABLE IF NOT EXISTS user_hobbies (
    hobby_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    hobby_name VARCHAR(60) NOT NULL,
    skill_level VARCHAR(20) DEFAULT 'Beginner',      -- Beginner / Intermediate / Expert
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- M2: Interactive Activity Discovery
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS activities (
    activity_id INT PRIMARY KEY,
    name VARCHAR(80) NOT NULL,
    category_id INT NOT NULL,
    description VARCHAR(300),
    duration_minutes INT NOT NULL,
    energy_level VARCHAR(10) NOT NULL,               -- Low / Medium / High
    moods VARCHAR(120) NOT NULL,                     -- comma list, e.g. 'Happy,Bored'
    location VARCHAR(20) NOT NULL DEFAULT 'Any',     -- Indoor / Outdoor / Any
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- ---------------------------------------------------------
-- Seed data
-- ---------------------------------------------------------

INSERT IGNORE INTO categories (category_id, name, description) VALUES
(1,  'Fitness & Sports',  'Move your body and build energy'),
(2,  'Arts & Crafts',     'Make something with your hands'),
(3,  'Music',             'Listen, play or create music'),
(4,  'Learning',          'Pick up a new skill or idea'),
(5,  'Outdoors & Nature', 'Get outside and breathe'),
(6,  'Cooking',           'Cook, bake and experiment'),
(7,  'Mindfulness',       'Slow down and recharge'),
(8,  'Social',            'Spend time with people'),
(9,  'Games & Puzzles',   'Challenge your brain'),
(10, 'Technology',        'Build and tinker with tech');

INSERT IGNORE INTO activities
(activity_id, name, category_id, description, duration_minutes, energy_level, moods, location) VALUES
(1,  'Quick home workout',        1, 'A 20 minute bodyweight circuit: squats, push-ups, planks.',              20,  'High',   'Energetic,Stressed,Bored',       'Indoor'),
(2,  'Evening jog',               1, 'An easy jog around your area at a pace you can talk at.',                30,  'High',   'Energetic,Stressed,Happy',       'Outdoor'),
(3,  'Beginner yoga flow',        1, 'Gentle stretches and poses to loosen up.',                               30,  'Low',    'Tired,Stressed,Calm',            'Indoor'),
(4,  'Play badminton',            1, 'Grab a friend and a racket for a few games.',                            60,  'High',   'Energetic,Happy,Bored',          'Outdoor'),
(5,  'Cycling ride',              1, 'Ride to a new place in your city.',                                      60,  'High',   'Energetic,Happy',                'Outdoor'),
(6,  'Sketch an object',          2, 'Pick anything on your desk and sketch it in pencil.',                    20,  'Low',    'Calm,Bored,Sad',                 'Indoor'),
(7,  'Watercolour painting',      2, 'Paint a simple landscape with basic colours.',                           60,  'Low',    'Calm,Happy,Sad',                 'Indoor'),
(8,  'Origami',                   2, 'Fold a crane, a frog and a boat from paper.',                            15,  'Low',    'Bored,Calm',                     'Indoor'),
(9,  'Journal decorating',        2, 'Decorate a journal page with doodles and stickers.',                     30,  'Low',    'Calm,Sad,Happy',                 'Indoor'),
(10, 'Clay modelling',            2, 'Shape a small figure with air-dry clay.',                                90,  'Medium', 'Calm,Stressed,Bored',            'Indoor'),
(11, 'Learn a song on guitar',    3, 'Pick one easy song and learn its chords.',                               45,  'Medium', 'Happy,Bored,Calm',               'Indoor'),
(12, 'Make a mood playlist',      3, 'Build a playlist that matches how you feel.',                            15,  'Low',    'Sad,Happy,Tired,Calm',           'Any'),
(13, 'Sing karaoke',              3, 'Sing along to your favourite songs.',                                    30,  'Medium', 'Happy,Energetic,Bored',          'Indoor'),
(14, 'Learn basic keyboard',      3, 'Learn the C major scale and a simple tune.',                             45,  'Medium', 'Bored,Calm',                     'Indoor'),
(15, 'Watch a TED talk',          4, 'Pick a talk on a topic you know nothing about.',                         20,  'Low',    'Bored,Tired,Calm',               'Any'),
(16, 'Learn 10 words of a language', 4, 'Pick a language and learn 10 useful words.',                          15,  'Low',    'Bored,Calm,Happy',               'Any'),
(17, 'Read a book chapter',       4, 'Read one chapter of a book you have been meaning to read.',              30,  'Low',    'Calm,Tired,Sad',                 'Any'),
(18, 'Free online mini course',   4, 'Finish one lesson of a free online course.',                             60,  'Medium', 'Bored,Energetic',                'Indoor'),
(19, 'Nature walk',               5, 'Walk in a park and notice five new things.',                             30,  'Low',    'Stressed,Sad,Calm,Tired',        'Outdoor'),
(20, 'Bird watching',             5, 'Sit quietly outside and spot as many birds as you can.',                 45,  'Low',    'Calm,Bored',                     'Outdoor'),
(21, 'Sunrise or sunset walk',    5, 'Catch the sky changing colour.',                                         30,  'Low',    'Sad,Calm,Happy',                 'Outdoor'),
(22, 'Short trek',                5, 'A half-day trek on an easy trail near you.',                             180, 'High',   'Energetic,Happy',                'Outdoor'),
(23, 'Start a plant pot',         5, 'Plant a seed or a cutting in a small pot.',                              20,  'Low',    'Calm,Sad,Bored',                 'Any'),
(24, 'Cook a new recipe',         6, 'Try one recipe you have never cooked before.',                           60,  'Medium', 'Happy,Bored,Energetic',          'Indoor'),
(25, 'Bake cookies',              6, 'Simple chocolate chip cookies from scratch.',                            60,  'Medium', 'Happy,Sad,Bored',                'Indoor'),
(26, 'Make a smoothie',           6, 'Blend fruit, yoghurt and honey into a smoothie.',                        10,  'Low',    'Tired,Happy',                    'Indoor'),
(27, 'Try a 15-min meal',         6, 'Cook a full meal in 15 minutes.',                                        15,  'Medium', 'Energetic,Bored',                'Indoor'),
(28, 'Guided meditation',         7, 'A 10 minute guided breathing meditation.',                               10,  'Low',    'Stressed,Tired,Sad,Calm',        'Any'),
(29, 'Gratitude journaling',      7, 'Write three things you are grateful for today.',                         10,  'Low',    'Sad,Stressed,Calm',              'Any'),
(30, 'Digital detox hour',        7, 'One hour with no phone. Read, walk or rest.',                            60,  'Low',    'Stressed,Tired',                 'Any'),
(31, 'Breathing exercise',        7, 'Box breathing: 4 in, 4 hold, 4 out, 4 hold.',                            5,   'Low',    'Stressed,Tired',                 'Any'),
(32, 'Call an old friend',        8, 'Call someone you have not spoken to in a while.',                        20,  'Low',    'Sad,Happy,Bored',                'Any'),
(33, 'Board game night',          8, 'Play a board game with family or friends.',                              90,  'Medium', 'Happy,Bored,Energetic',          'Indoor'),
(34, 'Volunteer locally',         8, 'Help at a local shelter, library or drive.',                             120, 'Medium', 'Happy,Sad,Energetic',            'Outdoor'),
(35, 'Cafe meetup',               8, 'Meet a friend for coffee and a chat.',                                   60,  'Low',    'Happy,Sad,Bored',                'Outdoor'),
(36, 'Solve a sudoku',            9, 'One medium sudoku puzzle.',                                              20,  'Low',    'Bored,Calm,Tired',               'Any'),
(37, 'Play chess online',         9, 'Play a couple of rapid games.',                                          30,  'Medium', 'Bored,Energetic,Happy',          'Indoor'),
(38, 'Jigsaw puzzle',             9, 'Work on a jigsaw puzzle for a while.',                                   60,  'Low',    'Calm,Stressed,Bored',            'Indoor'),
(39, 'Crossword',                 9, 'Finish today''s crossword.',                                             15,  'Low',    'Bored,Calm',                     'Any'),
(40, 'Build a mini website',      10,'Make a one-page HTML site about your favourite hobby.',                  90,  'Medium', 'Bored,Energetic,Happy',          'Indoor'),
(41, 'Learn a Python trick',      10,'Learn and try one new Python feature.',                                  30,  'Medium', 'Bored,Energetic',                'Indoor'),
(42, 'Photo walk with phone',     10,'Take 10 creative photos with your phone camera.',                        45,  'Medium', 'Happy,Bored,Calm',               'Outdoor');
