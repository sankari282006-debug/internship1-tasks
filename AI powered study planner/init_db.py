from database import get_connection, create_tables

# Create all tables
create_tables()

conn = get_connection()
cursor = conn.cursor()

# -----------------------------
# Insert Sample Subjects
# -----------------------------
subjects = [
    ("Python", "Hard", 3),
    ("Flask", "Medium", 2),
    ("SQLite", "Easy", 1),
    ("HTML & CSS", "Easy", 2),
    ("JavaScript", "Medium", 2)
]

# Check if subjects table is empty
cursor.execute("SELECT COUNT(*) FROM subjects")
count = cursor.fetchone()[0]

if count == 0:
    cursor.executemany(
        """
        INSERT INTO subjects(name, difficulty, priority)
        VALUES (?, ?, ?)
        """,
        subjects
    )

# -----------------------------
# Insert Sample Exams
# -----------------------------
cursor.execute("SELECT COUNT(*) FROM exams")
exam_count = cursor.fetchone()[0]

if exam_count == 0:
    cursor.execute("""
        INSERT INTO exams(subject_id, exam_date)
        VALUES (1, '2026-07-10')
    """)

    cursor.execute("""
        INSERT INTO exams(subject_id, exam_date)
        VALUES (2, '2026-07-15')
    """)

conn.commit()
conn.close()

print("Database initialized successfully!")
print("Sample data added!")