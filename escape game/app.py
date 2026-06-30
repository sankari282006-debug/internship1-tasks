from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import time
from datetime import datetime

app = Flask(
    __name__,
    static_folder="static",
    template_folder="templates"
)

app.secret_key="galaxy_escape_secret_2026"


DATABASE = "escape_room.db"


# ----------------------------
# Database Connection
# ----------------------------

def get_db():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    return conn


# ----------------------------
# Create Database
# ----------------------------

def initialize_database():

    conn = get_db()

    cursor = conn.cursor()

    cursor.execute("""

        CREATE TABLE IF NOT EXISTS leaderboard(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT,

            total_time INTEGER,

            hints INTEGER,

            score INTEGER,

            date_completed TEXT

        )

    """)

    conn.commit()
    conn.close()


initialize_database()


# ----------------------------
# Levels
# ----------------------------

LEVELS = [

    {
        "title": "Planet Puzzle",
        "question": "Which planet is called the Red Planet?",
        "answer": "mars",
        "hint": "Fourth planet from the Sun."
    },

    {
        "title": "Echo Cave",
        "question": "I speak without a mouth and hear without ears. What am I?",
        "answer": "echo",
        "hint": "You hear it in mountains."
    },

    {
        "title": "Secret Code",
        "question": "Decode : KHOOR",
        "answer": "hello",
        "hint": "Caesar Cipher +3"
    },

    {
        "title": "Binary Lock",
        "question": "01000111 01000001 01001100 01000001 01011000 01011001",
        "answer": "galaxy",
        "hint": "Convert Binary to Text"
    },

    {
        "title": "Math Gate",
        "question": "5 × 8 + 16 ÷ 4",
        "answer": "44",
        "hint": "Use BODMAS"
    },

    {
        "title": "Unscramble",
        "question": "Unscramble : TRAES",
        "answer": "stare",
        "hint": "Look at the stars"
    },

    {
        "title": "Final Escape",
        "question": "First letters of every previous answer + number answer",
        "answer": "mehg4s",
        "hint": "Use all previous answers"
    }

]


# ----------------------------
# Score
# ----------------------------

def calculate_score(total_time, hints):

    score = 1000

    score -= total_time

    score -= hints * 50

    if score < 0:
        score = 0

    return score


# ----------------------------
# Home
# ----------------------------

@app.route("/")
def home():

    return render_template("index.html")


# ----------------------------
# Login
# ----------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"].strip()

        if username == "":

            flash("Please enter your name.")

            return redirect(url_for("login"))

        session.clear()

        session["username"] = username

        session["level"] = 1

        session["hints"] = 0

        session["start_time"] = int(time.time())

        return redirect(url_for("level"))

    return render_template("login.html")
# ----------------------------
# Level
# ----------------------------

@app.route("/level", methods=["GET", "POST"])
def level():

    if "username" not in session:
        return redirect(url_for("login"))

    current_level = session["level"]

    if current_level > len(LEVELS):
        return redirect(url_for("complete"))

    puzzle = LEVELS[current_level - 1]

    message = ""

    if request.method == "POST":

        answer = request.form["answer"].strip().lower()

        if answer == puzzle["answer"]:

            session["level"] += 1

            if session["level"] > len(LEVELS):
                return redirect(url_for("complete"))

            return redirect(url_for("level"))

        else:

            message = " Wrong Password! Try Again."

    elapsed_time = int(time.time()) - session["start_time"]

    minutes = elapsed_time // 60

    seconds = elapsed_time % 60

    return render_template(

        "level.html",

        puzzle=puzzle,

        level=current_level,

        total=len(LEVELS),

        message=message,

        hints=session["hints"],

        mins=minutes,

        secs=seconds

    )


# ----------------------------
# Hint
# ----------------------------

@app.route("/hint")
def hint():

    if "username" not in session:
        return redirect(url_for("login"))

    level = session["level"]

    puzzle = LEVELS[level - 1]

    session["hints"] += 1

    flash("Hint : " + puzzle["hint"])

    return redirect(url_for("level"))


# ----------------------------
# Complete
# ----------------------------

@app.route("/complete")
def complete():

    if "username" not in session:
        return redirect(url_for("login"))

    total_time = int(time.time()) - session["start_time"]

    score = calculate_score(total_time, session["hints"])

    conn = get_db()

    conn.execute("""

        INSERT INTO leaderboard
        (username,total_time,hints,score,date_completed)

        VALUES(?,?,?,?,?)

    """,

    (

        session["username"],

        total_time,

        session["hints"],

        score,

        datetime.now().strftime("%d-%m-%Y %H:%M")

    ))

    conn.commit()

    leaderboard = conn.execute("""

        SELECT *

        FROM leaderboard

        ORDER BY score DESC,total_time ASC

        LIMIT 10

    """).fetchall()

    conn.close()

    return render_template(

        "complete.html",

        username=session["username"],

        mins=total_time // 60,

        secs=total_time % 60,

        score=score,

        hints=session["hints"],

        leaderboard=leaderboard

    )


# ----------------------------
# Leaderboard
# ----------------------------

@app.route("/leaderboard")
def leaderboard():

    conn = get_db()

    leaderboard = conn.execute("""

        SELECT *

        FROM leaderboard

        ORDER BY score DESC,total_time ASC

    """).fetchall()

    conn.close()

    return render_template(

        "leaderboard.html",

        leaderboard=leaderboard

    )


# ----------------------------
# Restart
# ----------------------------

@app.route("/restart")
def restart():

    username = session.get("username")

    session.clear()

    session["username"] = username

    session["level"] = 1

    session["hints"] = 0

    session["start_time"] = int(time.time())

    return redirect(url_for("level"))


# ----------------------------
# Logout
# ----------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


# ----------------------------
# Run
# ----------------------------

if __name__ == "__main__":

    app.run(debug=True)