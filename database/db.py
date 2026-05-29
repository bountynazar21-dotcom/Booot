import sqlite3
from pathlib import Path
from config import DB_PATH


def get_connection():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_column(cursor, table_name, column_name, column_def):
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]
    if column_name not in columns:
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def}")


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        telegram_id INTEGER PRIMARY KEY,
        username TEXT,
        first_name TEXT,
        has_played INTEGER DEFAULT 0,
        last_code TEXT,
        last_result TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS codes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE,
        is_used INTEGER DEFAULT 0,
        used_by INTEGER,
        used_at TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS plays (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER NOT NULL,
        code TEXT NOT NULL,
        player_choice TEXT,
        bot_choice TEXT,
        result TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    ensure_column(cursor, "users", "role", "TEXT DEFAULT 'customer'")
    ensure_column(cursor, "users", "is_subscribed", "INTEGER DEFAULT 0")
    ensure_column(cursor, "codes", "created_by", "INTEGER")

    conn.commit()
    conn.close()