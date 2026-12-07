-- ReviewPulse database
-- Run in MySQL:  mysql -u root -p < schema.sql

CREATE DATABASE IF NOT EXISTS review_manager;
USE review_manager;

-- One row per business owner who signs up
CREATE TABLE IF NOT EXISTS users (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    business_name  VARCHAR(150) NOT NULL,
    business_type  VARCHAR(30)  NOT NULL DEFAULT 'restaurant',  -- restaurant / clinic / other
    email          VARCHAR(150) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    alert_email    VARCHAR(150),                                -- where negative-review alerts go
    created_at     TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Every customer review belongs to one business (user)
CREATE TABLE IF NOT EXISTS reviews (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    user_id          INT NOT NULL,
    reviewer_name    VARCHAR(100) NOT NULL,
    rating           TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_text      TEXT,
    review_date      DATE NOT NULL,
    source           VARCHAR(30) NOT NULL DEFAULT 'Google',
    sentiment        VARCHAR(10) NOT NULL,          -- positive / neutral / negative
    sentiment_score  FLOAT NOT NULL DEFAULT 0,      -- -1 (very bad) to +1 (very good)
    category         VARCHAR(50) NOT NULL DEFAULT 'General',
    reply_text       TEXT,
    status           VARCHAR(10) NOT NULL DEFAULT 'new',  -- new / replied
    created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_date (user_id, review_date)
);
