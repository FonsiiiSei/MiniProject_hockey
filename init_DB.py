import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).with_name("eishockey.db")

STARTTEAMS = [
    (1, "EV Landshut", "EVL", "Landshut"),
    (2, "Kassel Huskies", "KAS", "Kassel"),
    (3, "Dresdner Eislöwen", "DRE", "Dresden"),
    (4, "Ravensburg Towerstars", "RAV", "Ravensburg"),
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

        connection.execute("""
            CREATE TABLE IF NOT EXISTS punktestand (
                team_id INTEGER PRIMARY KEY REFERENCES teams(id),
                punkte INTEGER NOT NULL DEFAULT 0
            )
        """)

        # Erst punktestand leeren, weil er auf teams verweist
        connection.execute("DELETE FROM punktestand")
        connection.execute("DELETE FROM teams")

        connection.executemany("""
            INSERT INTO teams (id, name, kuerzel, stadt)
            VALUES (?, ?, ?, ?)
        """, STARTTEAMS)

        # Für jedes Startteam eine Zeile mit derselben ID anlegen, Punkte starten bei 0
        connection.executemany("""
            INSERT INTO punktestand (team_id)
            VALUES (?)
        """, [(team[0],) for team in STARTTEAMS])


if __name__ == "__main__":
    init_db()