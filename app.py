from contextlib import closing
from flask import Flask, redirect, render_template, request, url_for
import sqlite3
import spieltag
from init_DB import DB_PATH, init_db
from db import team_speichern

app = Flask(__name__)
init_db()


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
        return spieltag.ergebnis_punkte_json(request.form)

    return render_template("ergebnisse.html", title="Ergebnisse", teams=teams)


@app.get("/tabelle")
def tabelle():
    return render_template(
        "bereich.html",
        title="Tabelle",
        description="Hier erscheint später die Tabelle aus den eingetragenen Ergebnissen.",
    )


if __name__ == "__main__":
    app.run()