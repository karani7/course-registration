-- Student Course Registration System
-- Database Schema (SQLite) — this file IS your "ERD + SQL Schema" deliverable's .sql half.
-- Draw the matching ERD (3 boxes: students, courses, registrations) in draw.io / Lucidchart
-- using the columns and foreign keys below.

DROP TABLE IF EXISTS registrations;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name     TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE courses (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    code          TEXT NOT NULL UNIQUE,      -- e.g. "CS101"
    title         TEXT NOT NULL,
    credits       INTEGER NOT NULL DEFAULT 3,
    capacity      INTEGER NOT NULL DEFAULT 30,
    seats_taken   INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE registrations (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL,
    course_id     INTEGER NOT NULL,
    status        TEXT NOT NULL DEFAULT 'REGISTERED',  -- REGISTERED | DROPPED
    registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES students (id),
    FOREIGN KEY (course_id) REFERENCES courses (id),
    UNIQUE (student_id, course_id)  -- a student can only register once per course
);
