"""Ініціалізація демонстраційної БД бібліотечного каталогу (SQLite)."""
import os
import pathlib
import sqlite3

from werkzeug.security import generate_password_hash

DB_PATH = os.environ.get("DB_PATH", "library.sqlite3")


def init_db(path=DB_PATH):
    pathlib.Path(path).unlink(missing_ok=True)
    conn = sqlite3.connect(path)
    conn.executescript(
        """
        CREATE TABLE readers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            card_no TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            password_hash TEXT NOT NULL
        );
        CREATE TABLE books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            shelf TEXT NOT NULL
        );
        CREATE TABLE loans (
            reader_id INTEGER NOT NULL,
            book_id INTEGER NOT NULL,
            due TEXT NOT NULL
        );
        """
    )
    # Демо-паролі зберігаються лише як хеш scrypt із сіллю (STOR-1)
    demo = [("LB-1001", "Ірина Коваль", "koval2024"), ("LB-1002", "Тарас Мельник", "taras777")]
    conn.executemany(
        "INSERT INTO readers(card_no, full_name, password_hash) VALUES (?, ?, ?)",
        [(card, name, generate_password_hash(pw)) for card, name, pw in demo],
    )
    conn.executemany(
        "INSERT INTO books(title, author, shelf) VALUES (?, ?, ?)",
        [
            ("Кобзар", "Тарас Шевченко", "A-01"),
            ("Тигролови", "Іван Багряний", "A-07"),
            ("Захар Беркут", "Іван Франко", "B-03"),
            ("Python для початківців", "Олена Бойко", "C-12"),
        ],
    )
    conn.executemany("INSERT INTO loans VALUES (?, ?, ?)", [(1, 2, "2026-12-20"), (2, 4, "2026-12-28")])
    conn.commit()
    conn.close()
    print(f"БД ініціалізовано: {path}")


if __name__ == "__main__":
    init_db()
