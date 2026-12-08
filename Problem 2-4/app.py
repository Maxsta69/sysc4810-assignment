import sqlite3
import os

from datetime import datetime, time
from flask import Flask, render_template, request, redirect, url_for, session

from password_file import add_user, verify_user

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY", "development-key-change-before-deployment")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PASSWORD_FILE = os.path.join(BASE_DIR, "passwd.txt")
WEAK_PASSWORD_FILE = os.path.join(BASE_DIR, "common_passwords.txt")
DATABASE = os.path.join(BASE_DIR, "justInvest.db")

def initialize_database():
    """Create the user-role database if it does not exist."""

    with sqlite3.connect(DATABASE) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY COLLATE NOCASE,
                role TEXT NOT NULL
            )
        """)

ROLE_PERMISSIONS = {
    "Client": [
        "View own account balance",
        "View own portfolio",
        "View Financial Advisor contact"
    ],

    "Premium Client": [
        "View own account balance",
        "View own portfolio",
        "View Financial Advisor contact",
        "Modify own portfolio",
        "View Financial Planner contact"
    ],

    "Financial Advisor": [
        "View any client's account balance",
        "View any client's portfolio",
        "Modify client portfolios",
        "View private consumer instruments"
    ],

    "Financial Planner": [
        "View any client's account balance",
        "View any client's portfolio",
        "Modify client portfolios",
        "View private consumer instruments",
        "View money market instruments"
    ],

    "Teller": [
        "View any client's account balance",
        "View any client's portfolio",
        "System access permitted from 9:00 AM to 5:00 PM"
    ]
}

def register_user(username, password, confirm_password):

    username = username.strip()

    # Check that passwords match
    if password != confirm_password:
        return False, "Passwords do not match."

    # Check username
    if not username:
        return False, "Usernames cannot be empty."

    # Check whether username already has an account
    with sqlite3.connect(DATABASE) as conn:
        existing = conn.execute(
            "SELECT username FROM users WHERE USERNAME = ?",
            (username,)
        ).fetchone()

    if existing:
        return False, "Username already exists."

    success, message = add_user(
        username,
        password,
        PASSWORD_FILE,
        WEAK_PASSWORD_FILE
    )

    if not success:
        return False, message

    # Assign the default role
    with sqlite3.connect(DATABASE) as conn:
        conn.execute(
            "INSERT INTO users (username, role) VALUES (?, ?)",
            (username, "Client")
        )

    return True, "Account successfully created!"

@app.route("/")
def home():
    return redirect(url_for("login"))
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        success, message = register_user(username, password, confirm_password)

        if success:
            return render_template("success.html", username = username.strip())

        return render_template("signup.html", message = message, message_type = "error")

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # Find the user and their assigned role
        with sqlite3.connect(DATABASE) as conn:
            user = conn.execute(
                """
                SELECT username, role
                FROM users
                WHERE username = ?
                """,
                (username,)
            ).fetchone()

        if user is None:
            return render_template("login.html", message = "Invalid username or password.")

        stored_username, role = user

        # Verify password using Problem 2
        if not verify_user(stored_username, password, PASSWORD_FILE):
            return render_template("login.html", message = "Invalid username or password.")

        # Restrict Teller access to business hours
        if role == "Teller":
            current_time = datetime.now().time()

            if not (time(9, 0) <= current_time < time (17, 0)):
                return render_template("login.html", message = "Tellers can only access the system between 9:00 AM and 5:00 PM.")

        # Create login session
        session.clear()
        session["username"] = stored_username
        session["role"] = role

        return redirect(url_for("dashboard"))

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():

    # Prevent users from accessing the dashboard without logging in
    if "username" not in session:
        return redirect(url_for("login"))

    username = session["username"]
    role = session["role"]

    # Enforce Teller's time restriction on dashboard access too
    if role == "Teller":
        current_time = datetime.now().time()

        if not (time(9, 0) <= current_time < time(17, 0)):
            session.clear

            return redirect(url_for("login"))

    permissions = ROLE_PERMISSIONS.get(role, [])

    return render_template("dashboard.html", username = username, role = role, permissions = permissions)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))



if __name__ == "__main__":
    initialize_database()
    app.run(debug = True)