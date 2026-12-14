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


def tabellen_anlegen():
    """Legt fehlende Tabellen an, ohne vorhandene Daten zu löschen."""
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

        connection.execute("""
            CREATE TABLE IF NOT EXISTS spiele (
                id INTEGER PRIMARY KEY,
                datum TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # n:m-Zwischentabelle: ein Team spielt viele Spiele, ein Spiel hat zwei Teams.
        # rolle, tore und punkte gehören zur Beziehung, nicht zum Team oder Spiel allein.
        connection.execute("""
            CREATE TABLE IF NOT EXISTS spiel_teams (
                spiel_id INTEGER NOT NULL REFERENCES spiele(id),
                team_id INTEGER NOT NULL REFERENCES teams(id),
                rolle TEXT NOT NULL CHECK (rolle IN ('heim', 'gast')),
                tore INTEGER NOT NULL,
                punkte INTEGER NOT NULL,
                PRIMARY KEY (spiel_id, team_id)
            )
        """)


def alle_datensaetze_loeschen():
    """Löscht alle Datensätze aus allen Tabellen, die Tabellen selbst bleiben bestehen."""
    tabellen_anlegen()
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        # Erst die Tabellen leeren, die auf andere verweisen, dann teams
        connection.execute("DELETE FROM spiel_teams")
        connection.execute("DELETE FROM spiele")
        connection.execute("DELETE FROM punktestand")
        connection.execute("DELETE FROM teams")


def init_db():
    """Löscht alle Datensätze und startet das System mit den Startteams neu."""
    alle_datensaetze_loeschen()
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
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