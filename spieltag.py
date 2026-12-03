from flask import jsonify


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

    ergebnisse = []
    spiele = zip(heimteam_ids, gastteam_ids, heimtore, gasttore)

    for zeile, (heimteam_id, gastteam_id, heim, gast) in enumerate(spiele, start=1):
        heim = int(heim)
        gast = int(gast)

        if heim < 0 or gast < 0:
            return jsonify({"fehler": f"Spiel {zeile}: Tore dürfen nicht negativ sein."}), 400

        if heim > gast:
            punkte_heim, punkte_auswaerts = 3, 0
        elif heim < gast:
            punkte_heim, punkte_auswaerts = 0, 3
        else:
            punkte_heim, punkte_auswaerts = 1, 1

        ergebnisse.append({
            "heimteam_id": int(heimteam_id),
            "gastteam_id": int(gastteam_id),
            "punkte_heim": punkte_heim,
            "punkte_auswaerts": punkte_auswaerts,
        })

    return jsonify(ergebnisse)