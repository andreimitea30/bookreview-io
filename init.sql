CREATE DATABASE IF NOT EXISTS books_db;
USE books_db;

CREATE TABLE IF NOT EXISTS books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    author VARCHAR(255) NOT NULL,
    description TEXT,
    avg_rating DECIMAL(3,2) DEFAULT 0.00,
    review_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    book_id INT NOT NULL,
    user_id INT NOT NULL,
    username VARCHAR(100) NOT NULL,
    rating INT NOT NULL,
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (book_id) REFERENCES books(id)
);

-- Seed books
INSERT INTO books (title, author, description) VALUES
('The Great Gatsby', 'F. Scott Fitzgerald', 'A story of wealth, ambition, and the American dream.'),
('To Kill a Mockingbird', 'Harper Lee', 'A powerful story of racial injustice and moral growth.'),
('1984', 'George Orwell', 'A dystopian novel about totalitarianism and surveillance.'),
('Pride and Prejudice', 'Jane Austen', 'A witty romantic novel of manners set in Regency England.'),
('The Hobbit', 'J.R.R. Tolkien', 'A fantasy adventure following Bilbo Baggins on an epic quest.');
