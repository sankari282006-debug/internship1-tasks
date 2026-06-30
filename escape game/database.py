import sqlite3

DATABASE = "escape_room.db"


def create_database():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    # Leaderboard Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS leaderboard(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT NOT NULL,

        total_time INTEGER NOT NULL,

        hints INTEGER DEFAULT 0,

        score INTEGER DEFAULT 0,

        date_completed TEXT

    )
    """)

    conn.commit()

    conn.close()

    print("Database Created Successfully!")


def clear_leaderboard():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("DELETE FROM leaderboard")

    conn.commit()

    conn.close()

    print("Leaderboard Cleared!")


def view_leaderboard():

    conn = sqlite3.connect(DATABASE)

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM leaderboard
        ORDER BY score DESC,
                 total_time ASC
    """)

    rows = cursor.fetchall()

    conn.close()

    print("\n========== LEADERBOARD ==========\n")

    if len(rows) == 0:

        print("No Records Found!")

    else:

        rank = 1

        for row in rows:

            print(
                f"{rank}. {row['username']} | "
                f"Score : {row['score']} | "
                f"Time : {row['total_time']} sec | "
                f"Hints : {row['hints']}"
            )

            rank += 1


if __name__ == "__main__":

    create_database()

    # Uncomment if required

    # clear_leaderboard()

    # view_leaderboard()