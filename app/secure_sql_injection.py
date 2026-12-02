"""Versión corregida del script original (CLI)."""
import re
import sqlite3
from contextlib import closing

USERNAME_RE = re.compile(r"[A-Za-z0-9_.-]{3,32}")


def get_user_info(username: str, db_path: str = "users.db"):
    if not USERNAME_RE.fullmatch(username):
        raise ValueError("Nombre de usuario inválido")
    with closing(sqlite3.connect(db_path)) as conn:
        cursor = conn.execute(
            "SELECT id, username, email FROM users WHERE username = ?", (username,)
        )
        return cursor.fetchall()


def main():
    username = input("Enter username: ").strip()
    try:
        print(get_user_info(username))
    except ValueError as exc:
        print(f"Error: {exc}")


if __name__ == "__main__":
    main()
