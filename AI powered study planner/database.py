import sqlite3

DATABASE = "study_planner.db"


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # -----------------------------
    # Subjects Table
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            priority INTEGER NOT NULL
        )
    """)

    # -----------------------------
    # Exams Table
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exams(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject_id INTEGER,
            exam_date TEXT NOT NULL,
            FOREIGN KEY(subject_id) REFERENCES subjects(id)
        )
    """)

    # -----------------------------
    # Study Schedule Table
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schedule(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            hours INTEGER NOT NULL,
            study_date TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    """)

    # -----------------------------
    # Study Streak Table
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS streak(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            last_date TEXT,
            streak_days INTEGER DEFAULT 0
        )
    """)

    # -----------------------------
    # Progress Table
    # -----------------------------
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progress(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            completed_topics INTEGER DEFAULT 0,
            total_topics INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print(" Database and tables created successfully!")