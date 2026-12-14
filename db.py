import sqlite3
from contextlib import closing

from init_DB import DB_PATH


def team_speichern(name, kuerzel, stadt):
    """Speichert ein Team und legt seinen Punktestand mit 0 Punkten an."""
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        cursor = connection.execute(
            "INSERT INTO teams (name, kuerzel, stadt) VALUES (?, ?, ?)",
            (name, kuerzel, stadt),
        )

        # lastrowid = die ID, die das neue Team gerade bekommen hat
        connection.execute(
            "INSERT INTO punktestand (team_id) VALUES (?)",
            (cursor.lastrowid,),
        )


def punkte_eintragen(ergebnisse):
    """Addiert die Punkte aus den Ergebnissen auf den Punktestand der Teams."""
    # Aus jedem Spiel zwei Einträge machen: (punkte, team_id), z.B.(1,0)
    punkte_pro_team = []
    for spiel in ergebnisse:
        punkte_pro_team.append((spiel["punkte_heim"], spiel["heimteam_id"]))
        punkte_pro_team.append((spiel["punkte_auswaerts"], spiel["gastteam_id"]))

    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        for spiel in ergebnisse:
            # Neues Spiel anlegen, lastrowid = seine ID
            cursor = connection.execute("INSERT INTO spiele DEFAULT VALUES")
            spiel_id = cursor.lastrowid

            # Pro Spiel zwei Zeilen in der n:m-Tabelle: Heim- und Gastteam
            connection.executemany("""
                INSERT INTO spiel_teams (spiel_id, team_id, rolle, tore, punkte)
                VALUES (?, ?, ?, ?, ?)
            """, [
                (spiel_id, spiel["heimteam_id"], "heim", spiel["tore_heim"], spiel["punkte_heim"]),
                (spiel_id, spiel["gastteam_id"], "gast", spiel["tore_gast"], spiel["punkte_auswaerts"]),
            ])

        # Die Punkte auf den bisherigen Stand des Teams draufrechnen
        connection.executemany("""
            UPDATE punktestand
            SET punkte = punkte + ?
            WHERE team_id = ?
        """, punkte_pro_team)
