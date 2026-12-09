import sqlite3
import bcrypt
import secrets

from datetime import datetime, timedelta

DB_PATH = "instance/tools.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        lastname TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('admin', 'user')),
        active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
        );
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS invites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('admin', 'user')),
        apps TEXT NOT NULL,
        token_hash TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        used INTEGER NOT NULL DEFAULT 0 CHECK (used IN (0, 1))
        );
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS app_grants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        app_name TEXT NOT NULL,
        UNIQUE(user_id, app_name),
        FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)

    conn.commit()
    conn.close()

    add_user(
        name="Admin",
        lastname="Tools",
        email="admin@tools.local",
        password="Admin12345678",
        role="admin",
        active=1,
    )


def add_user(name, lastname, email, password, role="user", active=1):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT 1 FROM users WHERE email =?", (email,))
    if cursor.fetchone() is not None:
        conn.close()
        return

    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(),
    ).decode("utf-8")

    cursor.execute(
        """
        INSERT INTO users (name, lastname, email, password_hash, role, active)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (name, lastname, email, password_hash, role, active),
    )
    conn.commit()
    conn.close()


def get_user_by_email(email):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, lastname, email, password_hash, role, active FROM users WHERE email = ?",
        (email,),
    )
    user = cursor.fetchone()
    conn.close()
    return user


def get_user_by_id(user_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, lastname, email, password_hash, role, active FROM users WHERE id = ?",
        (user_id,),
    )
    user = cursor.fetchone()
    conn.close()
    return user


def update_user_profile(user_id, name, lastname):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET name = ?, lastname = ? WHERE id = ?",
        (name, lastname, user_id),
    )
    conn.commit()
    conn.close()


def update_user_password(user_id, password):
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(),
    ).decode("utf-8")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (password_hash, user_id),
    )
    conn.commit()
    conn.close()


def create_invite(email, role, apps):

    token = secrets.token_urlsafe(32)

    token_hash = bcrypt.hashpw(
        token.encode("utf-8"),
        bcrypt.gensalt(),
    ).decode("utf-8")

    expires_at = (datetime.now() + timedelta(+7)).isoformat(timespec="seconds")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO invites (email, role, apps, token_hash, expires_at, used)
        VALUES (?, ?, ?, ?, ?, 0)""",
        (email, role, apps, token_hash, expires_at),
    )
    conn.commit()
    conn.close()

    return token
