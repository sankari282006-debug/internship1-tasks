from flask import Flask, render_template, request, jsonify
import sqlite3
import random
from datetime import datetime, timedelta

app = Flask(__name__)
DB = "weather.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            city        TEXT NOT NULL,
            searched_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def save_search(city):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO search_history (city, searched_at) VALUES (?, ?)",
              (city.title(), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT DISTINCT city FROM search_history ORDER BY id DESC LIMIT 6")
    rows = [r[0] for r in c.fetchall()]
    conn.close()
    return rows

CITY_DATA = {
    "chennai":     {"base_temp": 34, "humidity": 78, "condition": "Clear",        "wind": 14, "visibility": 8},
    "mumbai":      {"base_temp": 30, "humidity": 85, "condition": "Rain",          "wind": 22, "visibility": 5},
    "delhi":       {"base_temp": 38, "humidity": 42, "condition": "Haze",          "wind": 10, "visibility": 3},
    "bangalore":   {"base_temp": 26, "humidity": 65, "condition": "Clouds",        "wind": 11, "visibility": 9},
    "kolkata":     {"base_temp": 32, "humidity": 82, "condition": "Rain",          "wind": 13, "visibility": 6},
    "london":      {"base_temp": 14, "humidity": 72, "condition": "Clouds",        "wind": 18, "visibility": 9},
    "new york":    {"base_temp": 22, "humidity": 60, "condition": "Clear",         "wind": 16, "visibility": 10},
    "tokyo":       {"base_temp": 26, "humidity": 68, "condition": "Clouds",        "wind": 12, "visibility": 9},
    "paris":       {"base_temp": 16, "humidity": 65, "condition": "Drizzle",       "wind": 20, "visibility": 7},
    "dubai":       {"base_temp": 42, "humidity": 30, "condition": "Clear",         "wind": 8,  "visibility": 10},
    "moscow":      {"base_temp": 4,  "humidity": 80, "condition": "Snow",          "wind": 15, "visibility": 4},
    "singapore":   {"base_temp": 31, "humidity": 88, "condition": "Thunderstorm",  "wind": 20, "visibility": 6},
    "sydney":      {"base_temp": 18, "humidity": 55, "condition": "Clouds",        "wind": 25, "visibility": 10},
    "berlin":      {"base_temp": 13, "humidity": 70, "condition": "Rain",          "wind": 17, "visibility": 7},
    "toronto":     {"base_temp": 9,  "humidity": 62, "condition": "Clouds",        "wind": 21, "visibility": 9},
}

CONDITION_META = {
    "Clear":        {"icon": "☀️",  "theme": "clear",        "desc": "Clear sky"},
    "Rain":         {"icon": "🌧️", "theme": "rain",         "desc": "Moderate rain"},
    "Drizzle":      {"icon": "🌦️", "theme": "rain",         "desc": "Light drizzle"},
    "Clouds":       {"icon": "⛅",  "theme": "clouds",       "desc": "Partly cloudy"},
    "Snow":         {"icon": "❄️",  "theme": "snow",         "desc": "Light snow"},
    "Thunderstorm": {"icon": "⛈️",  "theme": "thunderstorm", "desc": "Thunderstorm"},
    "Haze":         {"icon": "🌫️", "theme": "clouds",       "desc": "Hazy conditions"},
}

DAYS = ["SUN","MON","TUE","WED","THU","FRI","SAT"]

def generate_weather(city):
    key  = city.lower().strip()
    data = CITY_DATA.get(key, {
        "base_temp":  random.randint(10, 38),
        "humidity":   random.randint(30, 90),
        "condition":  random.choice(list(CONDITION_META.keys())),
        "wind":       random.randint(5, 30),
        "visibility": random.randint(3, 10),
    })
    cond = data["condition"]
    meta = CONDITION_META[cond]
    temp = data["base_temp"] + random.randint(-2, 2)

    forecast = []
    for i in range(5):
        day      = datetime.now() + timedelta(days=i)
        day_cond = cond if i == 0 else random.choice(list(CONDITION_META.keys()))
        day_meta = CONDITION_META[day_cond]
        forecast.append({
            "day":  "TODAY" if i == 0 else DAYS[day.weekday()],
            "icon": day_meta["icon"],
            "desc": day_meta["desc"],
            "hi":   temp + random.randint(-1, 4),
            "lo":   temp - random.randint(3, 7),
        })

    indian = ["chennai","mumbai","delhi","bangalore","kolkata"]
    return {
        "city":       city.title(),
        "country":    "IN" if key in indian else "–",
        "temp":       temp,
        "feels_like": temp - random.randint(1, 3),
        "temp_min":   temp - random.randint(2, 4),
        "temp_max":   temp + random.randint(1, 4),
        "humidity":   data["humidity"],
        "wind":       data["wind"],
        "visibility": data["visibility"],
        "pressure":   random.randint(1005, 1020),
        "condition":  cond,
        "desc":       meta["desc"],
        "icon":       meta["icon"],
        "theme":      meta["theme"],
        "forecast":   forecast,
        "date":       datetime.now().strftime("%A, %d %B %Y"),
    }

@app.route("/")
def index():
    weather = generate_weather("Chennai")
    save_search("Chennai")
    history = get_history()
    return render_template("index.html", weather=weather, history=history)

@app.route("/search", methods=["POST"])
def search():
    city = request.form.get("city", "").strip()
    if not city:
        return jsonify({"error": "Enter a city name"}), 400
    weather = generate_weather(city)
    save_search(city)
    history = get_history()
    return jsonify({"weather": weather, "history": history})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)