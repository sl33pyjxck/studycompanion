import sqlite3
import os
from datetime import datetime
from typing import Optional, Dict, List

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database")
DB_PATH = os.path.join(DB_DIR, "studycompanion.db")

def get_connection() -> sqlite3.Connection:
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            last_login TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS login_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            login_time TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

def admin_exists() -> bool:
    conn = get_connection()
    row = conn.execute("SELECT COUNT(*) as cnt FROM users WHERE is_admin = 1").fetchone()
    conn.close()
    return row["cnt"] > 0

def create_user(username: str, email: str, password_hash: str) -> int:
    conn = get_connection()
    now = datetime.utcnow().isoformat()
    cursor = conn.execute(
        "INSERT INTO users (username, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
        (username, email, password_hash, now)
    )
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return user_id

def find_user_by_username(username: str) -> Optional[Dict]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None

def find_user_by_email(email: str) -> Optional[Dict]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None

def find_user_by_username_or_email(login: str) -> Optional[Dict]:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM users WHERE username = ? OR email = ?", (login, login)
    ).fetchone()
    conn.close()
    return dict(row) if row else None

def update_last_login(user_id: int):
    conn = get_connection()
    now = datetime.utcnow().isoformat()
    conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, user_id))
    conn.execute(
        "INSERT INTO login_history (user_id, login_time) VALUES (?, ?)",
        (user_id, now)
    )
    conn.commit()
    conn.close()

def get_all_users(search: str = "", sort_by: str = "username", sort_order: str = "asc") -> List[Dict]:
    conn = get_connection()
    valid_sort_columns = {"username", "email", "created_at", "last_login"}
    if sort_by not in valid_sort_columns:
        sort_by = "username"
    order = "ASC" if sort_order.lower() == "asc" else "DESC"
    if search:
        rows = conn.execute(
            f"SELECT id, username, email, is_admin, created_at, last_login FROM users "
            f"WHERE username LIKE ? OR email LIKE ? ORDER BY {sort_by} {order}",
            (f"%{search}%", f"%{search}%")
        ).fetchall()
    else:
        rows = conn.execute(
            f"SELECT id, username, email, is_admin, created_at, last_login FROM users "
            f"ORDER BY {sort_by} {order}"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def set_user_admin(user_id: int):
    conn = get_connection()
    conn.execute("UPDATE users SET is_admin = 1 WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

def get_login_history(user_id: int, limit: int = 50) -> List[Dict]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, login_time FROM login_history WHERE user_id = ? ORDER BY login_time DESC LIMIT ?",
        (user_id, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]
