from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "college_event_secret"

DB = "database.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS admin(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS events(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        date TEXT,
        venue TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS registrations(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student TEXT,
        email TEXT,
        event TEXT
    )
    """)

    cur.execute("SELECT * FROM admin")
    if not cur.fetchone():
        cur.execute(
            "INSERT INTO admin(username,password) VALUES(?,?)",
            ("admin", "admin123")
        )

    conn.commit()
    conn.close()


init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM admin WHERE username=? AND password=?",
            (username, password)
        )

        user = cur.fetchone()
        conn.close()

        if user:
            session["admin"] = username
            return redirect(url_for("admin"))
        else:
            return "Invalid Login!"

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/")


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if "admin" not in session:
        return redirect("/login")

    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        date = request.form["date"]
        venue = request.form["venue"]

        cur.execute(
            "INSERT INTO events(name,date,venue) VALUES(?,?,?)",
            (name, date, venue)
        )
        conn.commit()

    cur.execute("SELECT * FROM events")
    events = cur.fetchall()

    conn.close()

    return render_template("admin.html", events=events)


@app.route("/delete/<int:id>")
def delete_event(id):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("DELETE FROM events WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin")


@app.route("/events")
def events():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM events")
    events = cur.fetchall()

    conn.close()

    return render_template("events.html", events=events)


@app.route("/register/<event_name>", methods=["GET", "POST"])
def register(event_name):
    if request.method == "POST":
        student = request.form["student"]
        email = request.form["email"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO registrations(student,email,event) VALUES(?,?,?)",
            (student, email, event_name)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("certificate", student=student, event=event_name))

    return render_template("register.html", event_name=event_name)


@app.route("/certificate")
def certificate():
    student = request.args.get("student")
    event = request.args.get("event")
    date = datetime.now().strftime("%d-%m-%Y")

    return render_template(
        "certificate.html",
        student=student,
        event=event,
        date=date
    )


@app.route("/registrations")
def registrations():
    if "admin" not in session:
        return redirect("/login")

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM registrations")
    data = cur.fetchall()

    conn.close()

    return render_template("registrations.html", data=data)


if __name__ == "__main__":
    app.run(debug=True)
