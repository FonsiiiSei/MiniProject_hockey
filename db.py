import sqlite3

from init_DB import DB_PATH, init_db


def team_speichern(name, kuerzel, stadt):
    """Speichert ein Team in der SQLite-Datenbank."""
    init_db()

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            "INSERT INTO teams (name, kuerzel, stadt) VALUES (?, ?, ?)",
            (name, kuerzel, stadt),
        )
