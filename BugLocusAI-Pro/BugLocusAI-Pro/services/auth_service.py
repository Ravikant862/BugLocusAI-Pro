import os
import re
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "buglocus_users.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            avatar TEXT DEFAULT '',
            bio TEXT DEFAULT '',
            theme TEXT DEFAULT 'system'
        )
    """)
    # Lightweight migration for databases created by earlier versions.
    columns = {row[1] for row in conn.execute("PRAGMA table_info(users)").fetchall()}
    for name, ddl in {
        "avatar": "ALTER TABLE users ADD COLUMN avatar TEXT DEFAULT ''",
        "bio": "ALTER TABLE users ADD COLUMN bio TEXT DEFAULT ''",
        "theme": "ALTER TABLE users ADD COLUMN theme TEXT DEFAULT 'system'",
    }.items():
        if name not in columns:
            conn.execute(ddl)
    conn.commit()
    conn.close()


def create_user(name, email, password):
    init_db()
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name.strip(), email.strip().lower(), generate_password_hash(password))
        )
        conn.commit()
        return True, None
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."
    finally:
        conn.close()


def authenticate_user(email, password):
    init_db()
    conn = get_connection()
    user = conn.execute(
        "SELECT id, name, email, password_hash, avatar, bio, theme, created_at FROM users WHERE email = ?",
        (email.strip().lower(),)
    ).fetchone()
    conn.close()
    if user and check_password_hash(user["password_hash"], password):
        return dict(user)
    return None


def get_user(user_id):
    init_db()
    conn = get_connection()
    row = conn.execute(
        "SELECT id, name, email, avatar, bio, theme, created_at FROM users WHERE id=?",
        (user_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def update_profile(user_id, name, bio, avatar=""):
    if not name or len(name.strip()) < 2:
        return False, "Please enter a valid name."
    if len(bio or "") > 500:
        return False, "Bio must be 500 characters or less."
    conn = get_connection()
    conn.execute("UPDATE users SET name=?, bio=?, avatar=? WHERE id=?", (name.strip(), bio.strip(), avatar.strip(), user_id))
    conn.commit()
    conn.close()
    return True, None


def change_password(user_id, current_password, new_password):
    if len(new_password or "") < 8:
        return False, "New password must be at least 8 characters."
    conn = get_connection()
    row = conn.execute("SELECT password_hash FROM users WHERE id=?", (user_id,)).fetchone()
    if not row or not check_password_hash(row["password_hash"], current_password):
        conn.close()
        return False, "Current password is incorrect."
    conn.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(new_password), user_id))
    conn.commit()
    conn.close()
    return True, None


init_db()
