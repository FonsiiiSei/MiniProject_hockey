from contextlib import closing
from flask import Flask, redirect, render_template, request, url_for
import sqlite3
import init_DB
import spieltag
from init_DB import DB_PATH, tabellen_anlegen
from db import team_speichern

app = Flask(__name__)

# Fehlende Tabellen (z. B. spiele, spiel_teams) beim Start anlegen
tabellen_anlegen()


@app.get("/index")
def index():
    return render_template("index.html", title="Startseite")


@app.get("/teams")
def teams():
    return render_template(
        "team_erstellen.html",
        title="Teams",
        description="Hier kannst du ein neues Team anlegen.",
        erfolg=request.args.get("erfolg"),
    )


@app.route("/teams/neu", methods=["GET", "POST"])
def team_erstellen():
    template = "team_erstellen.html"
    title = "Team anlegen"

    if request.method == "GET":
        return render_template(template, title=title)

    name = request.form.get("name", "").strip()
    kuerzel = request.form.get("kuerzel", "").strip().upper()
    stadt = request.form.get("stadt", "").strip()

    if not name or not kuerzel or not stadt:
        return render_template(
            template,
            title=title,
            fehler="Bitte alle Felder ausfüllen.",
        )

    try:
        team_speichern(name, kuerzel, stadt)
    except sqlite3.IntegrityError:
        return render_template(
            template,
            title=title,
            fehler="Dieses Kürzel existiert bereits.",
        )

    return redirect(url_for("teams", erfolg="Das Team wurde erfolgreich angelegt."), code=303)


@app.route("/ergebnisse", methods=["GET", "POST"], endpoint="ergebnisse")
def ergebnisse():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        teams = connection.execute(
            "SELECT id, name FROM teams ORDER BY name"
        ).fetchall()

    if request.method == "POST":
        antwort = spieltag.ergebnis_punkte_json(request.form)

        # Bei einem Fehler kommt (Antwort, 400) zurück: Maske mit Meldung erneut zeigen
        if isinstance(antwort, tuple):
            fehler = antwort[0].get_json()["fehler"]
            return render_template("ergebnisse.html", title="Ergebnisse", teams=teams, fehler=fehler), 400

        return redirect(url_for("tabelle"), code=303)

    return render_template("ergebnisse.html", title="Ergebnisse", teams=teams)


@app.get("/tabelle")
def tabelle():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        # statistik: wertet die n:m-Tabelle spiel_teams pro Team aus.
        # spiel_teams wird mit sich selbst verbunden (eigen/gegner), um die Gegentore
        # zu bekommen: gleiches Spiel, anderes Team.
        # RANK(): gleiche Punkte = gleicher Platz (z. B. 1, 2, 2, 4)
        # LEFT JOIN: Teams ohne Spiele tauchen trotzdem auf (mit 0)
        platzierungen = connection.execute("""
            WITH statistik AS (
                SELECT
                    eigen.team_id,
                    COUNT(*) AS spiele,
                    SUM(eigen.punkte = 3) AS siege,
                    SUM(eigen.punkte = 1) AS unentschieden,
                    SUM(eigen.punkte = 0) AS niederlagen,
                    SUM(eigen.tore) AS tore,
                    SUM(gegner.tore) AS gegentore
                FROM spiel_teams AS eigen
                JOIN spiel_teams AS gegner
                    ON gegner.spiel_id = eigen.spiel_id
                   AND gegner.team_id != eigen.team_id
                GROUP BY eigen.team_id
            )
            SELECT
                -- Platz: erst nach Punkten, bei Gleichstand nach Tordifferenz
                RANK() OVER (
                    ORDER BY punktestand.punkte DESC,
                             COALESCE(statistik.tore - statistik.gegentore, 0) DESC
                ) AS platz,
                teams.name,
                teams.kuerzel,
                teams.stadt,
                punktestand.punkte,
                COALESCE(statistik.spiele, 0) AS spiele,
                COALESCE(statistik.siege, 0) AS siege,
                COALESCE(statistik.unentschieden, 0) AS unentschieden,
                COALESCE(statistik.niederlagen, 0) AS niederlagen,
                COALESCE(statistik.tore, 0) AS tore,
                COALESCE(statistik.gegentore, 0) AS gegentore,
                COALESCE(statistik.tore - statistik.gegentore, 0) AS differenz
            FROM punktestand
            JOIN teams ON teams.id = punktestand.team_id
            LEFT JOIN statistik ON statistik.team_id = teams.id
            ORDER BY punktestand.punkte DESC, differenz DESC, teams.name
        """).fetchall()

    return render_template("tabelle.html", title="Tabelle", platzierungen=platzierungen)


if __name__ == "__main__":
    init_DB.init_db()
    app.run()