"""
auth_db.py
SQLite-backed user authentication & profile store.
Handles: user registration, login verification, profile updates,
password changes, and preference storage.
"""

import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

# database/ lives at the project root, two levels up from this file
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_DIR = os.path.join(BASE_DIR, "database")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "users.db")


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the users table and seed a demo account on first run."""
    conn = _connect()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name     TEXT NOT NULL,
            email         TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'Analyst',
            photo         TEXT DEFAULT '',
            theme         TEXT DEFAULT 'dark',
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()

    # Seed a demo user so the app is presentable out-of-the-box.
    cur.execute("SELECT COUNT(*) AS c FROM users")
    if cur.fetchone()["c"] == 0:
        cur.execute(
            "INSERT INTO users (full_name, email, password_hash, role) VALUES (?,?,?,?)",
            ("Demo Analyst", "demo@autoeda.id",
             generate_password_hash("demo123"), "Administrator"),
        )
        conn.commit()
    conn.close()


def create_user(full_name, email, password):
    """Register a new user. Returns (success, message)."""
    if not full_name or not email or not password:
        return False, "All fields are required."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    conn = _connect()
    try:
        conn.execute(
            "INSERT INTO users (full_name, email, password_hash) VALUES (?,?,?)",
            (full_name.strip(), email.strip().lower(), generate_password_hash(password)),
        )
        conn.commit()
        return True, "Account created successfully."
    except sqlite3.IntegrityError:
        return False, "An account with that email already exists."
    finally:
        conn.close()


def verify_user(email, password):
    """Validate credentials. Returns the user dict on success, else None."""
    conn = _connect()
    row = conn.execute(
        "SELECT * FROM users WHERE email = ?", (email.strip().lower(),)
    ).fetchone()
    conn.close()
    if row and check_password_hash(row["password_hash"], password):
        return dict(row)
    return None


def get_user(user_id):
    conn = _connect()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_profile(user_id, full_name, email, photo=None):
    conn = _connect()
    try:
        if photo is not None:
            conn.execute(
                "UPDATE users SET full_name=?, email=?, photo=? WHERE id=?",
                (full_name, email.strip().lower(), photo, user_id),
            )
        else:
            conn.execute(
                "UPDATE users SET full_name=?, email=? WHERE id=?",
                (full_name, email.strip().lower(), user_id),
            )
        conn.commit()
        return True, "Profile updated."
    except sqlite3.IntegrityError:
        return False, "That email is already in use."
    finally:
        conn.close()


def change_password(user_id, current_password, new_password):
    user = get_user(user_id)
    if not user or not check_password_hash(user["password_hash"], current_password):
        return False, "Current password is incorrect."
    if len(new_password) < 4:
        return False, "New password must be at least 4 characters."
    conn = _connect()
    conn.execute(
        "UPDATE users SET password_hash=? WHERE id=?",
        (generate_password_hash(new_password), user_id),
    )
    conn.commit()
    conn.close()
    return True, "Password changed successfully."


def set_theme(user_id, theme):
    conn = _connect()
    conn.execute("UPDATE users SET theme=? WHERE id=?", (theme, user_id))
    conn.commit()
    conn.close()
