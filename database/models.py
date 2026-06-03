from database.db import get_connection


def ensure_column(cursor, table_name, column_name, column_def):
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = [row[1] for row in cursor.fetchall()]

    if column_name not in columns:
        cursor.execute(
            f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_def}"
        )


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        telegram_id INTEGER PRIMARY KEY,
        username TEXT,
        first_name TEXT,
        role TEXT DEFAULT 'customer',
        has_played INTEGER DEFAULT 0,
        is_subscribed INTEGER DEFAULT 0,
        last_code TEXT,
        last_result TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS codes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        created_by INTEGER,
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

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS prizes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        stock INTEGER DEFAULT 0
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS registrations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER NOT NULL,
        username TEXT,
        first_name TEXT,
        game_code TEXT,
        seller_id INTEGER,
        seller_name TEXT,
        registered_at TEXT DEFAULT CURRENT_TIMESTAMP
    )
    """)

    ensure_column(cursor, "registrations", "game_code", "TEXT")
    ensure_column(cursor, "registrations", "seller_id", "INTEGER")
    ensure_column(cursor, "registrations", "seller_name", "TEXT")

    conn.commit()
    conn.close()


# USERS

def create_or_update_user(telegram_id, username, first_name):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO users (telegram_id, username, first_name)
    VALUES (?, ?, ?)
    ON CONFLICT(telegram_id) DO UPDATE SET
        username=excluded.username,
        first_name=excluded.first_name
    """, (telegram_id, username, first_name))

    conn.commit()
    conn.close()


def get_user(telegram_id):
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute(
        "SELECT * FROM users WHERE telegram_id = ?",
        (telegram_id,)
    ).fetchone()

    conn.close()
    return row


def set_user_role(telegram_id, role):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET role = ? WHERE telegram_id = ?",
        (role, telegram_id)
    )

    conn.commit()
    conn.close()


def set_user_code(telegram_id, code):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET last_code = ? WHERE telegram_id = ?",
        (code, telegram_id)
    )

    conn.commit()
    conn.close()


def set_user_subscription(telegram_id, is_subscribed: bool):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET is_subscribed = ? WHERE telegram_id = ?",
        (1 if is_subscribed else 0, telegram_id)
    )

    conn.commit()
    conn.close()


def has_user_won(telegram_id):
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute("""
    SELECT COUNT(*) as total
    FROM plays
    WHERE telegram_id = ? AND result = 'win'
    """, (telegram_id,)).fetchone()

    conn.close()
    return row["total"] > 0


# CODES

def create_code(code, created_by):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO codes (code, created_by) VALUES (?, ?)",
        (code.upper(), created_by)
    )

    conn.commit()
    conn.close()


def get_code(code):
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute(
        "SELECT * FROM codes WHERE code = ?",
        (code.upper(),)
    ).fetchone()

    conn.close()
    return row


# PLAYS

def create_play(telegram_id, code, player_choice, bot_choice, result):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO plays (telegram_id, code, player_choice, bot_choice, result)
    VALUES (?, ?, ?, ?, ?)
    """, (telegram_id, code.upper(), player_choice, bot_choice, result))

    conn.commit()
    conn.close()


def get_total_plays():
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute("SELECT COUNT(*) as total FROM plays").fetchone()

    conn.close()
    return row["total"]


def get_total_wins():
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute(
        "SELECT COUNT(*) as total FROM plays WHERE result = 'win'"
    ).fetchone()

    conn.close()
    return row["total"]


# PRIZES

def set_prize_stock(name, stock):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO prizes (name, stock)
    VALUES (?, ?)
    ON CONFLICT(name) DO UPDATE SET stock = excluded.stock
    """, (name, int(stock)))

    conn.commit()
    conn.close()


def add_prize_stock(name, amount):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO prizes (name, stock)
    VALUES (?, ?)
    ON CONFLICT(name) DO UPDATE SET stock = stock + excluded.stock
    """, (name, int(amount)))

    conn.commit()
    conn.close()


def get_prize(name):
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute(
        "SELECT * FROM prizes WHERE name = ?",
        (name,)
    ).fetchone()

    conn.close()
    return row


def get_all_prizes():
    conn = get_connection()
    cursor = conn.cursor()

    rows = cursor.execute("""
    SELECT *
    FROM prizes
    ORDER BY id ASC
    """).fetchall()

    conn.close()
    return rows


def reserve_prize(name, telegram_id):
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute("""
    SELECT *
    FROM prizes
    WHERE name = ?
    """, (name,)).fetchone()

    if not row or row["stock"] <= 0:
        conn.close()
        return None

    cursor.execute("""
    UPDATE prizes
    SET stock = stock - 1
    WHERE name = ? AND stock > 0
    """, (name,))

    conn.commit()

    updated = cursor.execute(
        "SELECT * FROM prizes WHERE name = ?",
        (name,)
    ).fetchone()

    conn.close()
    return updated


# SETTINGS

def get_setting(key, default=None):
    conn = get_connection()
    cursor = conn.cursor()

    row = cursor.execute(
        "SELECT value FROM settings WHERE key = ?",
        (key,)
    ).fetchone()

    conn.close()
    return default if not row else row["value"]


def set_setting(key, value):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO settings (key, value)
    VALUES (?, ?)
    ON CONFLICT(key) DO UPDATE SET value = excluded.value
    """, (key, str(value)))

    conn.commit()
    conn.close()


# REGISTRATIONS

def get_seller_data_by_code(game_code):
    code_row = get_code(game_code)

    if not code_row:
        return None, "невідомо"

    seller_id = code_row["created_by"]

    if not seller_id:
        return None, "невідомо"

    seller = get_user(seller_id)

    if not seller:
        return seller_id, str(seller_id)

    return seller_id, seller["first_name"] or str(seller_id)


def add_registration(telegram_id, username, first_name, game_code):
    seller_id, seller_name = get_seller_data_by_code(game_code)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO registrations (
        telegram_id,
        username,
        first_name,
        game_code,
        seller_id,
        seller_name
    )
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        telegram_id,
        username,
        first_name,
        game_code,
        seller_id,
        seller_name,
    ))

    conn.commit()
    conn.close()


def get_all_registrations():
    conn = get_connection()
    cursor = conn.cursor()

    rows = cursor.execute("""
    SELECT *
    FROM registrations
    ORDER BY registered_at DESC
    """).fetchall()

    conn.close()
    return rows


def get_today_registrations():
    conn = get_connection()
    cursor = conn.cursor()

    rows = cursor.execute("""
    SELECT *
    FROM registrations
    WHERE date(registered_at) = date('now')
    ORDER BY registered_at DESC
    """).fetchall()

    conn.close()
    return rows