from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Database connection using sqlite
def get_db_connection():
    conn = sqlite3.connect("studentmanagement.db")
    conn.row_factory = sqlite3.Row  # lets you access columns by name
    return conn

# Home page
@app.route('/')
def index():
    conn = get_db_connection()
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template('index.html', students=students)

# Add student
@app.route('/add', methods=('GET', 'POST'))
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        class_name = request.form['class']
        roll_number = request.form['roll_number']
        contact = request.form['contact']

        conn = get_db_connection()
        conn.execute("INSERT INTO students (name, age, class, roll_number, contact) VALUES (?, ?, ?, ?, ?)",
                     (name, age, class_name, roll_number, contact))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    return render_template('add_student.html')

# Search student
@app.route('/search', methods=('GET', 'POST'))
def search_student():
    student = None
    if request.method == 'POST':
        roll_number = request.form['roll_number']
        conn = get_db_connection()
        student = conn.execute("SELECT * FROM students WHERE roll_number = ?", (roll_number,)).fetchone()
        conn.close()
    return render_template('search_student.html', student=student)

# Student details
@app.route('/details/<int:id>')
def student_details(id):
    conn = get_db_connection()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (id,)).fetchone()
    conn.close()
    return render_template('student_details.html', student=student)

# Edit student
@app.route('/edit/<int:id>', methods=('GET', 'POST'))
def edit_student(id):
    conn = get_db_connection()
    student = conn.execute("SELECT * FROM students WHERE id = ?", (id,)).fetchone()

    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        class_name = request.form['class']
        roll_number = request.form['roll_number']
        contact = request.form['contact']

        conn.execute("UPDATE students SET name=?, age=?, class=?, roll_number=?, contact=? WHERE id=?",
                     (name, age, class_name, roll_number, contact, id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    conn.close()
    return render_template('edit_student.html', student=student)

# Delete student
@app.route('/delete/<int:id>')
def delete_student(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM students WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
