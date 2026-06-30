from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DATABASE = "database.db"


# --------------------------
# Create Database
# --------------------------
def create_database():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings(
            id INTEGER PRIMARY KEY,
            theme TEXT,
            time_format TEXT,
            timezone TEXT
        )
    """)

    cursor.execute("SELECT * FROM settings WHERE id=1")

    if cursor.fetchone() is None:
        cursor.execute("""
            INSERT INTO settings
            VALUES
            (1,'dark','12','Asia/Kolkata')
        """)

    conn.commit()
    conn.close()


create_database()


# --------------------------
# Home Page
# --------------------------
@app.route("/")
def home():

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM settings WHERE id=1")

    settings = cursor.fetchone()

    conn.close()

    return render_template("index.html", settings=settings)


# --------------------------
# Save Settings
# --------------------------
@app.route("/save_settings", methods=["POST"])
def save_settings():

    data = request.json

    theme = data["theme"]
    time_format = data["time_format"]
    timezone = data["timezone"]

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("""
        UPDATE settings
        SET
            theme=?,
            time_format=?,
            timezone=?
        WHERE id=1
    """, (theme, time_format, timezone))

    conn.commit()

    conn.close()

    return jsonify({"message": "Settings Saved"})


if __name__ == "__main__":
    app.run(debug=True)