from flask import Flask, request, redirect, render_template_string
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Database connection
def get_db():
    conn = sqlite3.connect("remindly.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create database
with get_db() as db:
    db.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            reminder_time TEXT NOT NULL
        )
    """)

# Website design
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>REMINDLY - Smart Reminder</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #101426;
            color: white;
            margin: 0;
            padding: 30px;
        }
        .container {
            max-width: 750px;
            margin: auto;
        }
        h1 {
            color: #a78bfa;
            text-align: center;
        }
        .subtitle {
            text-align: center;
            color: #bbbbcc;
        }
        .card {
            background: #202943;
            padding: 22px;
            border-radius: 12px;
            margin-top: 20px;
        }
        input, textarea {
            width: 100%;
            box-sizing: border-box;
            padding: 12px;
            margin: 8px 0;
            border: none;
            border-radius: 6px;
        }
        button {
            background: #8b5cf6;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 6px;
            cursor: pointer;
        }
        .reminder {
            background: #303b59;
            padding: 15px;
            border-radius: 8px;
            margin: 12px 0;
        }
        .delete {
            background: #dc4545;
            margin-top: 10px;
        }
        .time {
            color: #c4b5fd;
        }
    </style>
</head>
<body>
<div class="container">

    <h1>REMINDLY</h1>
    <p class="subtitle">Your Life. Your Schedule. Your Reminder.</p>

    <div class="card">
        <h2>Add New Reminder</h2>

        <form method="POST" action="/add">
            <input type="text" name="title"
                   placeholder="Reminder title" required>

            <textarea name="description"
                      placeholder="Description"></textarea>

            <label>Select Date and Time</label>
            <input type="datetime-local" name="reminder_time"
                   required>

            <button type="submit">Add Reminder</button>
        </form>
    </div>

    <div class="card">
        <h2>My Reminders</h2>

        {% if reminders %}
            {% for reminder in reminders %}
                <div class="reminder">
                    <h3>{{ reminder.title }}</h3>
                    <p>{{ reminder.description }}</p>
                    <p class="time">
                        {{ reminder.reminder_time }}
                    </p>

                    <form method="POST"
                          action="/delete/{{ reminder.id }}">
                        <button class="delete" type="submit">
                            Delete Reminder
                        </button>
                    </form>
                </div>
            {% endfor %}
        {% else %}
            <p>No reminders yet. Add your first reminder!</p>
        {% endif %}
    </div>

</div>
</body>
</html>
"""

# Home page
@app.route("/")
def home():
    with get_db() as db:
        reminders = db.execute(
            "SELECT * FROM reminders ORDER BY reminder_time"
        ).fetchall()

    return render_template_string(HTML, reminders=reminders)

# Add reminder
@app.route("/add", methods=["POST"])
def add_reminder():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    reminder_time = request.form.get("reminder_time", "").strip()

    if title and reminder_time:
        try:
            datetime.strptime(reminder_time, "%Y-%m-%dT%H:%M")
            with get_db() as db:
                db.execute(
                    """INSERT INTO reminders
                    (title, description, reminder_time)
                    VALUES (?, ?, ?)""",
                    (title, description, reminder_time)
                )
        except ValueError:
            pass

    return redirect("/")

# Delete reminder
@app.route("/delete/<int:reminder_id>", methods=["POST"])
def delete_reminder(reminder_id):
    with get_db() as db:
        db.execute(
            "DELETE FROM reminders WHERE id = ?",
            (reminder_id,)
        )

    return redirect("/")

# Run website
if __name__ == "__main__":
    app.run(debug=True)
