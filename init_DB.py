import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).with_name("eishockey.db")

STARTTEAMS = [
    ("EV Landshut", "EVL", "Landshut"),
    ("Kassel Huskies", "KAS", "Kassel"),
    ("Dresdner Eislöwen", "DRE", "Dresden"),
    ("Ravensburg Towerstars", "RAV", "Ravensburg"),
]


def init_db():
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                kuerzel TEXT NOT NULL UNIQUE,
                stadt TEXT NOT NULL
            )
        """)

        connection.executemany("""
            INSERT INTO teams (name, kuerzel, stadt)
            VALUES (?, ?, ?)
            ON CONFLICT(kuerzel) DO NOTHING
        """, STARTTEAMS)


if __name__ == "__main__":
    init_db()