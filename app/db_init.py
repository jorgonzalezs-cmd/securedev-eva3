"""Crea la base de datos de ejemplo (usuarios con hash de contraseña)."""
import os
import sqlite3
from contextlib import closing
from werkzeug.security import generate_password_hash


def get_db_path() -> str:
    return os.environ.get("DB_PATH", "users.db")


def init_db(path: str | None = None) -> None:
    path = path or get_db_path()
    with closing(sqlite3.connect(path)) as conn:
        conn.execute("DROP TABLE IF EXISTS users")
        conn.execute(
            "CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, "
            "email TEXT NOT NULL, password_hash TEXT NOT NULL, role TEXT NOT NULL)"
        )
        seed = [("alice", "alice@securedev.test", "role-user"), ("bob", "bob@securedev.test", "role-user"),
                ("admin", "admin@securedev.test", "role-admin")]
        for username, email, role in seed:
            conn.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                (username, email, generate_password_hash(os.urandom(8).hex()), role),
            )
        conn.commit()


if __name__ == "__main__":
    init_db()
