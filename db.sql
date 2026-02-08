CREATE DATABASE face_attendance;
USE face_attendance;

CREATE TABLE admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    face_encoding BLOB NOT NULL
);

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50),
    name VARCHAR(100),
    face_encoding LONGBLOB
);

CREATE TABLE attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(50),
    name VARCHAR(100),
    date DATE,
    time TIME,
    UNIQUE(student_id, date)
);

