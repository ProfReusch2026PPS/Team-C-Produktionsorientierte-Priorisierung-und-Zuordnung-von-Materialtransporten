"""Szenarien der Sensitivitätsanalyse laden (data/testdaten/sensitivitaet/szenarien.csv).

Variiert wird nur die Fahrzeit PICKSORT <-> RASS (Median je Station × 0,7786 / 1 / 1,3053, aus
ergebnisse/parametertabelle.csv). Alle übrigen Werte stehen mit szenario = "alle" in derselben
Datei und bleiben konstant. Erläuterung: docs/sensitivitaetsszenarien.md

Beispiel (Konkurrenzfall, Szenario für die Parameterwahl):
    from src.sensitivitaet import fahrzeit_fn, szenarien
    from src.testdatensatz import KONKURRENZ, lade_testdatensatz
    fahrzeuge, _, lieferungen, bedarf = lade_testdatensatz(KONKURRENZ)
    m = Modell(env, regel, fahrzeuge, lieferungen,
               fahrzeit_fn=fahrzeit_fn("PW-fahrzeit-hoch"), beladezeit=0, entladezeit=0)

Aufruf als Übersicht:  python -m src.sensitivitaet
"""
import csv

from .db import PROJEKT

DATEI = PROJEKT / "data" / "testdaten" / "sensitivitaet" / "szenarien.csv"
PREFIX = "fahrzeit_PICKSORT_"


def _zeilen(datei=DATEI):
    with open(datei, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def szenarien(rolle=None, datei=DATEI):
    """Liste der Szenario-IDs, optional gefiltert nach Rolle ('Parameterwahl' oder 'abschließende Prüfung')."""
    ids = []
    for z in _zeilen(datei):
        if z["szenario"] != "alle" and z["szenario"] not in ids and rolle in (None, z["rolle"]):
            ids.append(z["szenario"])
    return ids


def parameter(szenario, datei=DATEI):
    """Alle Parameter eines Szenarios einschließlich der konstanten Werte (szenario = 'alle')."""
    werte = {}
    for z in _zeilen(datei):
        if z["szenario"] in ("alle", szenario):
            w = z["wert"]
            werte[z["parameter"]] = int(w) if w.lstrip("-").isdigit() else w
    if not any(k.startswith(PREFIX) for k in werte):
        raise KeyError(f"Unbekanntes Szenario: {szenario}")
    return werte


def fahrzeit_fn(szenario, datei=DATEI):
    """Fahrzeitfunktion fahrzeit(a, b) für ein Szenario, symmetrisch, wie in testdatensatz.py."""
    tab = {}
    for k, v in parameter(szenario, datei).items():
        if k.startswith(PREFIX):
            ziel = k[len(PREFIX):]
            tab[("PICKSORT", ziel)] = tab[(ziel, "PICKSORT")] = v

    def fahrzeit(a, b):
        if a == b:
            return 0
        if (a, b) in tab:
            return tab[(a, b)]
        raise KeyError(f"Keine Fahrzeit {a} -> {b} im Szenario {szenario}")
    return fahrzeit


if __name__ == "__main__":
    for s in szenarien():
        p = parameter(s)
        fz = ", ".join(f"{k[len(PREFIX):]} {v} s" for k, v in p.items() if k.startswith(PREFIX))
        print(f"{s:22s} {fz}   Eingangsdaten: {p['eingangsdaten']}")
