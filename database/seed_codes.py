from database.db import get_connection


def seed_codes():
    conn = get_connection()
    cursor = conn.cursor()

    codes = [
        "SHOP001",
        "SHOP002",
        "SHOP003",
        "SHOP004",
        "SHOP005",
    ]

    for code in codes:
        try:
            cursor.execute(
                "INSERT INTO codes (code) VALUES (?)",
                (code,)
            )
        except:
            pass

    conn.commit()
    conn.close()


if __name__ == "__main__":
    seed_codes()