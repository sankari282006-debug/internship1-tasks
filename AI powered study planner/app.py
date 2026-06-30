from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime, timedelta
import random

app = Flask(__name__)
app.secret_key = "studyplannersecret"

DATABASE = "study_planner.db"


# -----------------------------
# Database Connection
# -----------------------------
def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# -----------------------------
# Home Page
# -----------------------------
@app.route("/")
def index():
    conn = get_connection()

    subjects = conn.execute("SELECT * FROM subjects").fetchall()
    exams = conn.execute(
        "SELECT * FROM exams ORDER BY exam_date ASC"
    ).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM schedule"
    ).fetchone()[0]

    completed = conn.execute(
        "SELECT COUNT(*) FROM schedule WHERE completed=1"
    ).fetchone()[0]

    progress = 0
    if total > 0:
        progress = int((completed / total) * 100)

    quotes = [
        "Success is the sum of small efforts repeated every day.",
        "Study now, shine later.",
        "Dream big. Study bigger.",
        "One chapter today is one step closer to success.",
        "Consistency beats talent."
    ]

    quote = random.choice(quotes)

    conn.close()

    return render_template(
        "index.html",
        subjects=subjects,
        exams=exams,
        progress=progress,
        quote=quote
    )


# -----------------------------
# Subjects
# -----------------------------
@app.route("/subjects")
def subjects():

    conn = get_connection()

    subjects = conn.execute(
        "SELECT * FROM subjects ORDER BY name"
    ).fetchall()

    conn.close()

    return render_template(
        "subjects.html",
        subjects=subjects
    )


# -----------------------------
# Add Subject
# -----------------------------
@app.route("/add_subject", methods=["GET", "POST"])
def add_subject():

    if request.method == "POST":

        name = request.form["name"]
        difficulty = request.form["difficulty"]
        priority = request.form["priority"]

        conn = get_connection()

        conn.execute(
            """
            INSERT INTO subjects
            (name,difficulty,priority)
            VALUES(?,?,?)
            """,
            (name, difficulty, priority)
        )

        conn.commit()
        conn.close()

        flash("Subject Added Successfully!")

        return redirect(url_for("subjects"))

    return render_template("add_subject.html")


# -----------------------------
# Edit Subject
# -----------------------------
@app.route("/edit_subject/<int:id>", methods=["GET", "POST"])
def edit_subject(id):

    conn = get_connection()

    subject = conn.execute(
        "SELECT * FROM subjects WHERE id=?",
        (id,)
    ).fetchone()

    if request.method == "POST":

        name = request.form["name"]
        difficulty = request.form["difficulty"]
        priority = request.form["priority"]

        conn.execute(
            """
            UPDATE subjects
            SET name=?,
                difficulty=?,
                priority=?
            WHERE id=?
            """,
            (name, difficulty, priority, id)
        )

        conn.commit()
        conn.close()

        flash("Subject Updated!")

        return redirect(url_for("subjects"))

    conn.close()

    return render_template(
        "edit_subject.html",
        subject=subject,
        exams=exams,
        progress=progress,
        quote=quote
    )


# -----------------------------
# Delete Subject
# -----------------------------
@app.route("/delete_subject/<int:id>")
def delete_subject(id):

    conn = get_connection()

    conn.execute(
        "DELETE FROM subjects WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    flash("Subject Deleted!")

    return redirect(url_for("subjects"))


# -----------------------------
# Exams
# -----------------------------
@app.route("/exams")
def exams():

    conn = get_connection()

    exams = conn.execute(
        """
        SELECT exams.id,
               subjects.name,
               exam_date
        FROM exams
        JOIN subjects
        ON exams.subject_id = subjects.id
        ORDER BY exam_date
        """
    ).fetchall()

    conn.close()

    return render_template(
        "exams.html",
        exams=exams
    )


# -----------------------------
# Add Exam
# -----------------------------
@app.route("/add_exam", methods=["GET", "POST"])
def add_exam():

    conn = get_connection()

    subjects = conn.execute(
        "SELECT * FROM subjects"
    ).fetchall()

    if request.method == "POST":

        subject = request.form["subject"]

        exam_date = request.form["exam_date"]

        conn.execute(
            """
            INSERT INTO exams
            (subject_id,exam_date)
            VALUES(?,?)
            """,
            (subject, exam_date)
        )

        conn.commit()
        conn.close()

        flash("Exam Added!")

        return redirect(url_for("exams"))

    conn.close()

    return render_template(
        "add_exam.html",
        subjects=subjects
    )


# -----------------------------
# AI Planner
# -----------------------------
@app.route("/planner")
def planner():

    conn = get_connection()

    subjects = conn.execute(
        "SELECT * FROM subjects ORDER BY priority DESC"
    ).fetchall()

    conn.execute("DELETE FROM schedule")

    today = datetime.today()

    for i, subject in enumerate(subjects):

        if subject["difficulty"] == "Hard":
            hours = 3
        elif subject["difficulty"] == "Medium":
            hours = 2
        else:
            hours = 1

        study_day = today + timedelta(days=i)

        conn.execute(
            """
            INSERT INTO schedule
            (subject,hours,study_date,completed)
            VALUES(?,?,?,0)
            """,
            (
                subject["name"],
                hours,
                study_day.strftime("%Y-%m-%d")
            )
        )

    conn.commit()

    schedule = conn.execute(
        "SELECT * FROM schedule"
    ).fetchall()

    conn.close()

    return render_template(
        "planner.html",
        schedule=schedule
    )


# -----------------------------
# Progress
# -----------------------------
@app.route("/progress")
def progress():

    conn = get_connection()

    tasks = conn.execute(
        "SELECT * FROM schedule"
    ).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM schedule"
    ).fetchone()[0]

    completed = conn.execute(
        "SELECT COUNT(*) FROM schedule WHERE completed=1"
    ).fetchone()[0]

    percentage = 0

    if total > 0:
        percentage = int((completed / total) * 100)

    conn.close()

    return render_template(
        "progress.html",
        tasks=tasks,
        percentage=percentage
    )


# -----------------------------
# Mark Completed
# -----------------------------
@app.route("/complete/<int:id>")
def complete(id):

    conn = get_connection()

    conn.execute(
        """
        UPDATE schedule
        SET completed=1
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("progress"))


# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)