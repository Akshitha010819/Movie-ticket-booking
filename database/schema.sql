-- ============================================================
-- Movie Ticket Booking System - Database Schema
-- Run this file once to set up the database:
--   mysql -u root -p < schema.sql
-- ============================================================

DROP DATABASE IF EXISTS movie_booking;
CREATE DATABASE movie_booking CHARACTER SET utf8mb4;
USE movie_booking;


-- Movies that are currently running
CREATE TABLE movies (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    title       VARCHAR(150) NOT NULL,
    genre       VARCHAR(60),
    language    VARCHAR(40),
    duration    INT,                -- minutes
    rating      VARCHAR(10),        -- U, UA, A ...
    poster_url  VARCHAR(300),
    description TEXT
);


-- A show is one screening of a movie (date + time + screen)
CREATE TABLE shows (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    movie_id    INT NOT NULL,
    show_date   DATE NOT NULL,
    show_time   TIME NOT NULL,
    screen      VARCHAR(30) DEFAULT 'Screen 1',
    price       DECIMAL(6,2) NOT NULL DEFAULT 150.00,
    total_seats INT NOT NULL DEFAULT 60,
    FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE
);


-- One row per booking made by a customer
CREATE TABLE bookings (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    show_id       INT NOT NULL,
    customer_name VARCHAR(100) NOT NULL,
    email         VARCHAR(120),
    phone         VARCHAR(20),
    amount        DECIMAL(8,2) NOT NULL,
    booked_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (show_id) REFERENCES shows(id) ON DELETE CASCADE
);


-- Which exact seats a booking took (e.g. A1, A2).
-- The UNIQUE key stops the same seat being sold twice for one show.
CREATE TABLE booked_seats (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    show_id     INT NOT NULL,
    booking_id  INT NOT NULL,
    seat_no     VARCHAR(5) NOT NULL,
    UNIQUE KEY uq_seat_per_show (show_id, seat_no),
    FOREIGN KEY (show_id)    REFERENCES shows(id)    ON DELETE CASCADE,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE CASCADE
);


-- ------------------------------------------------------------
-- Some sample data so the app has something to show
-- ------------------------------------------------------------
INSERT INTO movies (title, genre, language, duration, rating, poster_url, description) VALUES
('Interstellar',      'Sci-Fi',   'English', 169, 'UA',
 'https://image.tmdb.org/t/p/w300/gEU2QniE6E77NI6lCU6MxlNBvIx.jpg',
 'A team of explorers travel through a wormhole in space to ensure humanity''s survival.'),
('Inception',         'Thriller', 'English', 148, 'UA',
 'https://image.tmdb.org/t/p/w300/oYuLEt3zVCKq57qu2F8dT7NIa6f.jpg',
 'A thief who steals corporate secrets through dream-sharing technology.'),
('3 Idiots',          'Comedy',   'Hindi',   170, 'U',
 'https://image.tmdb.org/t/p/w300/66A9MqXOyVFCssoloscw79z8Tew.jpg',
 'Two friends search for their long lost companion who inspired them to think differently.'),
('The Dark Knight',   'Action',   'English', 152, 'UA',
 'https://image.tmdb.org/t/p/w300/qJ2tW6WMUDux911r6m7haRef0WH.jpg',
 'Batman faces the Joker, a criminal mastermind who wants to see the city burn.');

-- Shows for the next couple of days (adjust dates as you like)
INSERT INTO shows (movie_id, show_date, show_time, screen, price, total_seats) VALUES
(1, CURDATE(),                  '10:00:00', 'Screen 1', 200.00, 60),
(1, CURDATE(),                  '18:30:00', 'Screen 1', 250.00, 60),
(2, CURDATE(),                  '14:00:00', 'Screen 2', 180.00, 60),
(2, CURDATE() + INTERVAL 1 DAY, '21:00:00', 'Screen 2', 220.00, 60),
(3, CURDATE(),                  '11:30:00', 'Screen 3', 150.00, 60),
(4, CURDATE(),                  '20:00:00', 'Screen 1', 250.00, 60),
(4, CURDATE() + INTERVAL 1 DAY, '16:00:00', 'Screen 1', 200.00, 60);
