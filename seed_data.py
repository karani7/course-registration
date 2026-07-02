"""
Run once after creating the database to load demo courses:
    python seed_data.py
"""
import sqlite3

conn = sqlite3.connect("registration.db")
cur = conn.cursor()

courses = [
    ("CS101", "Introduction to Programming", 3, 30),
    ("CS201", "Data Structures", 4, 25),
    ("CS301", "Database Systems", 3, 20),
    ("MATH101", "Calculus I", 4, 40),
    ("ENG101", "Academic Writing", 2, 35),
]

cur.executemany(
    "INSERT OR IGNORE INTO courses (code, title, credits, capacity) VALUES (?, ?, ?, ?)",
    courses,
)

conn.commit()
conn.close()
print(f"Seeded {len(courses)} courses into registration.db")
