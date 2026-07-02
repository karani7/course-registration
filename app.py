"""
Student Course Registration System
Feature map (matches the task cards on the Trello board):
  Card 5 -> Login & Authentication   -> /signup, /login, /logout
  Card 8 -> View Available Courses   -> /courses
  Card 6 -> Register for Courses     -> /courses/<id>/register
  Card 7 -> Drop Courses             -> /courses/<id>/drop
  Card 8 -> View Registered Courses  -> /my-courses
"""
import sqlite3
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "change-this-in-production"  # needed for session cookies
DB_PATH = "registration.db"


# ---------- Database helpers ----------
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as conn, open("schema.sql") as f:
        conn.executescript(f.read())


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "student_id" not in session:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


# ---------- Card 5: Login & Authentication ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        full_name = request.form["full_name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not full_name or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("signup"))

        db = get_db()
        existing = db.execute("SELECT id FROM students WHERE email = ?", (email,)).fetchone()
        if existing:
            flash("An account with that email already exists.", "error")
            return redirect(url_for("signup"))

        db.execute(
            "INSERT INTO students (full_name, email, password_hash) VALUES (?, ?, ?)",
            (full_name, email, generate_password_hash(password)),
        )
        db.commit()
        flash("Account created. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        db = get_db()
        student = db.execute("SELECT * FROM students WHERE email = ?", (email,)).fetchone()

        if student is None or not check_password_hash(student["password_hash"], password):
            flash("Invalid email or password.", "error")
            return redirect(url_for("login"))

        session["student_id"] = student["id"]
        session["student_name"] = student["full_name"]
        return redirect(url_for("courses"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------- Card 8: View Available Courses ----------
@app.route("/courses")
@login_required
def courses():
    db = get_db()
    all_courses = db.execute("SELECT * FROM courses ORDER BY code").fetchall()
    my_registrations = db.execute(
        "SELECT course_id FROM registrations WHERE student_id = ? AND status = 'REGISTERED'",
        (session["student_id"],),
    ).fetchall()
    registered_ids = {row["course_id"] for row in my_registrations}
    return render_template("courses.html", courses=all_courses, registered_ids=registered_ids)


# ---------- Card 6: Register for Courses ----------
@app.route("/courses/<int:course_id>/register", methods=["POST"])
@login_required
def register_course(course_id):
    db = get_db()
    course = db.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()

    if course is None:
        flash("Course not found.", "error")
        return redirect(url_for("courses"))

    if course["seats_taken"] >= course["capacity"]:
        flash(f"{course['code']} is full.", "error")
        return redirect(url_for("courses"))

    existing = db.execute(
        "SELECT * FROM registrations WHERE student_id = ? AND course_id = ?",
        (session["student_id"], course_id),
    ).fetchone()

    try:
        if existing and existing["status"] == "DROPPED":
            db.execute(
                "UPDATE registrations SET status = 'REGISTERED', registered_at = CURRENT_TIMESTAMP WHERE id = ?",
                (existing["id"],),
            )
        elif existing is None:
            db.execute(
                "INSERT INTO registrations (student_id, course_id) VALUES (?, ?)",
                (session["student_id"], course_id),
            )
        else:
            flash("You are already registered for this course.", "error")
            return redirect(url_for("courses"))

        db.execute(
            "UPDATE courses SET seats_taken = seats_taken + 1 WHERE id = ?", (course_id,)
        )
        db.commit()
        flash(f"Registered for {course['code']} - {course['title']}.", "success")
    except sqlite3.IntegrityError:
        db.rollback()
        flash("Registration failed. Please try again.", "error")

    return redirect(url_for("courses"))


# ---------- Card 7: Drop Courses ----------
@app.route("/courses/<int:course_id>/drop", methods=["POST"])
@login_required
def drop_course(course_id):
    db = get_db()
    reg = db.execute(
        "SELECT * FROM registrations WHERE student_id = ? AND course_id = ? AND status = 'REGISTERED'",
        (session["student_id"], course_id),
    ).fetchone()

    if reg is None:
        flash("You are not registered for this course.", "error")
        return redirect(url_for("my_courses"))

    db.execute("UPDATE registrations SET status = 'DROPPED' WHERE id = ?", (reg["id"],))
    db.execute(
        "UPDATE courses SET seats_taken = MAX(seats_taken - 1, 0) WHERE id = ?", (course_id,)
    )
    db.commit()
    flash("Course dropped.", "success")
    return redirect(url_for("my_courses"))


# ---------- Card 8: View Registered Courses ----------
@app.route("/my-courses")
@login_required
def my_courses():
    db = get_db()
    rows = db.execute(
        """
        SELECT c.* FROM courses c
        JOIN registrations r ON r.course_id = c.id
        WHERE r.student_id = ? AND r.status = 'REGISTERED'
        ORDER BY c.code
        """,
        (session["student_id"],),
    ).fetchall()
    return render_template("my_courses.html", courses=rows)


@app.route("/")
def index():
    return redirect(url_for("courses") if "student_id" in session else url_for("login"))


if __name__ == "__main__":
    import os
    if not os.path.exists(DB_PATH):
        init_db()
        print("Database initialized.")
    app.run(debug=True)
