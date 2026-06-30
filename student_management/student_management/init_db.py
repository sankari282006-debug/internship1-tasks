import sqlite3

# Connect (creates studentmanagement.db if it doesn't exist)
conn = sqlite3.connect("studentmanagement.db")
cursor = conn.cursor()

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL,
    class TEXT,
    roll_number TEXT UNIQUE,
    contact TEXT
)
""")

conn.commit()
conn.close()

print("Database and table created successfully!")

