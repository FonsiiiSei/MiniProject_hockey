from flask import jsonify

from db import punkte_eintragen


def ergebnis_punkte_json(formular):
    heimteam_ids = formular.getlist("heimteam_id")
    gastteam_ids = formular.getlist("gastteam_id")
    heimtore = formular.getlist("heimtore")
    gasttore = formular.getlist("gasttore")

    anzahl_spiele = len(heimteam_ids)
    if anzahl_spiele == 0 or not (
        anzahl_spiele == len(gastteam_ids) == len(heimtore) == len(gasttore)
    ):
        return jsonify({"fehler": "Bitte für jedes Spiel beide Teams und Tore angeben."}), 400

    alle_teams = heimteam_ids + gastteam_ids
    if len(alle_teams) != len(set(alle_teams)): ## set erlaubt jede ID nur einmal
        return jsonify({"fehler": "Jedes Team darf nur einmal ausgewählt werden."}), 400

    ergebnisse = []
    spiele = zip(heimteam_ids, gastteam_ids, heimtore, gasttore)

    for zeile, (heimteam_id, gastteam_id, heim, gast) in enumerate(spiele, start=1):
        # Formularwerte sind Text: ohne int() wäre "2" > "10"
        heim = int(heim)
        gast = int(gast)

        if heim > gast:
            punkte_heim, punkte_auswaerts = 3, 0
        elif heim < gast:
            punkte_heim, punkte_auswaerts = 0, 3
        else:
            punkte_heim, punkte_auswaerts = 1, 1

        ergebnisse.append({
            "heimteam_id": int(heimteam_id),
            "gastteam_id": int(gastteam_id),
            "tore_heim": heim,
            "tore_gast": gast,
            "punkte_heim": punkte_heim,
            "punkte_auswaerts": punkte_auswaerts,
        })

    punkte_eintragen(ergebnisse)
    return jsonify(ergebnisse)