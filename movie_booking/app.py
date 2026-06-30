from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'vampire_secret_2026'

DB = 'booking.db'

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        genre TEXT,
        duration INTEGER,
        rating TEXT,
        description TEXT,
        language TEXT DEFAULT 'Tamil'
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS theatres (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        location TEXT,
        total_seats INTEGER DEFAULT 40
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS shows (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        movie_id INTEGER,
        theatre_id INTEGER,
        show_date TEXT,
        show_time TEXT,
        price REAL DEFAULT 150.0,
        FOREIGN KEY(movie_id) REFERENCES movies(id),
        FOREIGN KEY(theatre_id) REFERENCES theatres(id)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        show_id INTEGER,
        user_name TEXT NOT NULL,
        user_email TEXT NOT NULL,
        seats TEXT NOT NULL,
        total_amount REAL,
        booked_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(show_id) REFERENCES shows(id)
    )''')

    c.execute('SELECT COUNT(*) FROM movies')
    if c.fetchone()[0] == 0:
        movies = [
            ('Bloody Throne', 'Thriller', 148, 'A', 'A dark saga of power, betrayal and revenge.', 'Tamil'),
            ('Crimson Night', 'Horror', 132, 'A', 'When the city sleeps, the hunt begins.', 'Tamil'),
            ('Shadow of the King', 'Action', 160, 'U/A', 'One man. One mission. No mercy.', 'Tamil'),
            ('Velvet Requiem', 'Drama', 155, 'U/A', 'Love blooms in the darkest corners.', 'Hindi'),
            ('Eternal Dusk', 'Sci-Fi', 142, 'U', 'The last sunrise humanity will ever see.', 'English'),
        ]
        c.executemany('INSERT INTO movies (title, genre, duration, rating, description, language) VALUES (?,?,?,?,?,?)', movies)

        theatres = [
            ('Dracula Cinemas', 'Anna Nagar, Chennai', 40),
            ('Midnight Screens', 'T Nagar, Chennai', 40),
            ('Gothic Multiplex', 'Velachery, Chennai', 40),
        ]
        c.executemany('INSERT INTO theatres (name, location, total_seats) VALUES (?,?,?)', theatres)

        shows = [
            (1, 1, '2026-06-15', '10:00 AM', 180.0),
            (1, 1, '2026-06-15', '02:00 PM', 180.0),
            (1, 2, '2026-06-15', '06:00 PM', 200.0),
            (2, 1, '2026-06-15', '10:00 AM', 150.0),
            (2, 3, '2026-06-15', '03:00 PM', 170.0),
            (3, 2, '2026-06-15', '11:00 AM', 160.0),
            (3, 2, '2026-06-15', '07:30 PM', 220.0),
            (4, 3, '2026-06-15', '01:00 PM', 140.0),
            (5, 1, '2026-06-16', '04:00 PM', 190.0),
            (5, 3, '2026-06-16', '08:00 PM', 210.0),
        ]
        c.executemany('INSERT INTO shows (movie_id, theatre_id, show_date, show_time, price) VALUES (?,?,?,?,?)', shows)

    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = get_db()
    movies = conn.execute('SELECT * FROM movies').fetchall()
    conn.close()
    return render_template('index.html', movies=movies)

@app.route('/movie/<int:movie_id>')
def movie_detail(movie_id):
    conn = get_db()
    movie = conn.execute('SELECT * FROM movies WHERE id=?', (movie_id,)).fetchone()
    shows = conn.execute('''
        SELECT s.*, t.name as theatre_name, t.location
        FROM shows s JOIN theatres t ON s.theatre_id = t.id
        WHERE s.movie_id=?
        ORDER BY s.show_date, s.show_time
    ''', (movie_id,)).fetchall()
    conn.close()
    return render_template('movie_detail.html', movie=movie, shows=shows)

@app.route('/select_seats/<int:show_id>')
def select_seats(show_id):
    conn = get_db()
    show = conn.execute('''
        SELECT s.*, m.title, m.duration, m.rating, t.name as theatre_name, t.location, t.total_seats
        FROM shows s
        JOIN movies m ON s.movie_id = m.id
        JOIN theatres t ON s.theatre_id = t.id
        WHERE s.id=?
    ''', (show_id,)).fetchone()

    bookings = conn.execute('SELECT seats FROM bookings WHERE show_id=?', (show_id,)).fetchall()
    booked_seats = []
    for b in bookings:
        booked_seats.extend(b['seats'].split(','))
    conn.close()

    rows = ['A', 'B', 'C', 'D']
    cols = list(range(1, 11))
    return render_template('select_seats.html', show=show, booked_seats=booked_seats, rows=rows, cols=cols)

@app.route('/confirm_booking', methods=['POST'])
def confirm_booking():
    show_id = request.form.get('show_id')
    selected = request.form.get('selected_seats', '')
    if not selected:
        flash('Please select at least one seat!', 'error')
        return redirect(url_for('select_seats', show_id=show_id))

    conn = get_db()
    show = conn.execute('''
        SELECT s.*, m.title, t.name as theatre_name, t.location
        FROM shows s
        JOIN movies m ON s.movie_id = m.id
        JOIN theatres t ON s.theatre_id = t.id
        WHERE s.id=?
    ''', (show_id,)).fetchone()
    conn.close()

    seats_list = selected.split(',')
    total = len(seats_list) * show['price']
    return render_template('confirm_booking.html', show=show, seats=seats_list, total=total, selected=selected)

@app.route('/book', methods=['POST'])
def book():
    show_id = request.form.get('show_id')
    name = request.form.get('name')
    email = request.form.get('email')
    seats = request.form.get('seats')
    total = request.form.get('total')

    if not all([show_id, name, email, seats]):
        flash('All fields are required!', 'error')
        return redirect(url_for('index'))

    conn = get_db()
    bookings = conn.execute('SELECT seats FROM bookings WHERE show_id=?', (show_id,)).fetchall()
    booked = []
    for b in bookings:
        booked.extend(b['seats'].split(','))

    requested = seats.split(',')
    conflict = [s for s in requested if s in booked]
    if conflict:
        flash(f'Seats {", ".join(conflict)} were just booked. Please reselect.', 'error')
        conn.close()
        return redirect(url_for('select_seats', show_id=show_id))

    conn.execute(
        'INSERT INTO bookings (show_id, user_name, user_email, seats, total_amount) VALUES (?,?,?,?,?)',
        (show_id, name, email, seats, total)
    )
    booking_id = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
    conn.commit()

    show = conn.execute('''
        SELECT s.*, m.title, t.name as theatre_name, t.location
        FROM shows s JOIN movies m ON s.movie_id=m.id JOIN theatres t ON s.theatre_id=t.id
        WHERE s.id=?
    ''', (show_id,)).fetchone()
    conn.close()

    return render_template('booking_success.html', booking_id=booking_id, name=name,
                           email=email, seats=requested, total=total, show=show)

@app.route('/manage')
def manage():
    conn = get_db()
    bookings = conn.execute('''
        SELECT b.*, m.title, t.name as theatre_name, s.show_date, s.show_time
        FROM bookings b
        JOIN shows s ON b.show_id = s.id
        JOIN movies m ON s.movie_id = m.id
        JOIN theatres t ON s.theatre_id = t.id
        ORDER BY b.booked_at DESC
    ''').fetchall()
    conn.close()
    return render_template('manage.html', bookings=bookings)

@app.route('/cancel/<int:booking_id>', methods=['POST'])
def cancel(booking_id):
    conn = get_db()
    conn.execute('DELETE FROM bookings WHERE id=?', (booking_id,))
    conn.commit()
    conn.close()
    flash('Booking cancelled successfully.', 'success')
    return redirect(url_for('manage'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)