from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Create database and table
conn = sqlite3.connect("todo.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT NOT NULL,
    description TEXT ,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed INTEGER DEFAULT 0 
)
""")

conn.commit()
conn.close()


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        task = request.form["todo_name"]
        description = request.form["description"]

        conn = sqlite3.connect("todo.db")
        cursor = conn.cursor()

        cursor.execute(
            """INSERT INTO tasks(task, description) 
             VALUES(?,?)""",
            (task, description)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    conn = sqlite3.connect("todo.db")
    cursor = conn.cursor()

    search = request.args.get("search")

    if search:
        cursor.execute(
            "SELECT * FROM tasks WHERE task LIKE ?",
            ('%' + search + '%',)
        )
    else:
        cursor.execute("SELECT * FROM tasks")

    tasks = cursor.fetchall()

    conn.close()

    return render_template(
        "index.html",
        tasks=tasks
    )


@app.route("/delete/<int:id>")
def delete(id):

    conn = sqlite3.connect("todo.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM tasks WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/complete/<int:id>")
def complete(id):

    conn = sqlite3.connect("todo.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE tasks
        SET completed =
        CASE
            WHEN completed = 0 THEN 1
            ELSE 0
        END
        WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    conn = sqlite3.connect("todo.db")
    cursor = conn.cursor()

    if request.method == "POST":

        new_task = request.form["task"]

        cursor.execute(
            "UPDATE tasks SET task=? WHERE id=?",
            (new_task, id)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    cursor.execute(
        "SELECT * FROM tasks WHERE id=?",
        (id,)
    )

    task = cursor.fetchone()

    conn.close()

    return render_template(
    "edit.html",
    task=task
)
    


if __name__ == "__main__":
    app.run(debug=True)