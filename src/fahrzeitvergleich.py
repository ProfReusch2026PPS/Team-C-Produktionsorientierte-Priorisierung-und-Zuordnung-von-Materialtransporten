"""M5: Fahrzeitstufen vergleichen. Aufruf: python -m src.fahrzeitvergleich"""

import csv
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from .db import PROJEKT
from .planer import REGELN
from .pruefung import pruefe_bericht
from .pruefung_alle import lies_protokoll
from .simulation import VERSUCHSFAELLE, schreibe_protokoll, simuliere


ERGEBNISSE = PROJEKT / "ergebnisse"
STUFEN = ("niedrig", "basis", "hoch")


def versuch(szenario, regel, stufe, ordner):
    modell = simuliere(regel, szenario=szenario, fahrzeitstufe=stufe)
    name = f"ereignisprotokoll_{regel}_{szenario}"
    if stufe != "basis":
        name += f"_{stufe}"
    datei = ordner / f"{name}.csv"
    schreibe_protokoll(datei, modell.log)
    log = lies_protokoll(datei)
    if stufe == "basis" and log != lies_protokoll(ERGEBNISSE / datei.name):
        raise ValueError(f"{name}: Abweichung vom gespeicherten Hauptlauf")

    fehler, unpruefbar, offen = pruefe_bericht(log)
    if fehler or offen or modell.abgeschlossene_montagen != set(modell.bedarfstermine):
        raise ValueError(f"{name}: {fehler}, {offen}, {modell.bericht}")
    if szenario == "stressfall_2" and "P12" in unpruefbar:
        raise ValueError(f"{name}: Fahrzeugentzug fehlt")

    gruende = Counter(e["zustand"] for e in log if e["ereignis"] == "bearbeitung_verpasst")
    ende = max(int(e["zeit"]) for e in log if e["ereignis"] == "montage_ende")
    return {
        "szenario": szenario, "regel": regel, "fahrzeitstufe": stufe,
        "letztes_montageende_s": ende, "montagen": len(modell.abgeschlossene_montagen),
        "verpasst_material": gruende["grund=material"],
        "verpasst_station_belegt": gruende["grund=station_belegt"],
        "verpasst_vorgaenger": gruende["grund=vorgaenger"],
        "verstoesse": len(fehler), "nicht_pruefbar": " | ".join(unpruefbar),
        "protokoll": datei.name,
    }


def main():
    with TemporaryDirectory(dir=ERGEBNISSE) as temp:
        ordner = Path(temp)
        zeilen = []
        for szenario in VERSUCHSFAELLE:
            for regel in REGELN:
                gruppe = [versuch(szenario, regel, stufe, ordner) for stufe in STUFEN]
                basis = next(z["letztes_montageende_s"] for z in gruppe if z["fahrzeitstufe"] == "basis")
                for z in gruppe:
                    z["differenz_zur_basis_s"] = z["letztes_montageende_s"] - basis
                zeilen.extend(gruppe)
                print(szenario, regel, [z["letztes_montageende_s"] for z in gruppe])

        tabelle = ordner / "fahrzeitvergleich.csv"
        with tabelle.open("w", newline="", encoding="utf-8-sig") as datei:
            writer = csv.DictWriter(datei, fieldnames=zeilen[0].keys(), delimiter=";")
            writer.writeheader()
            writer.writerows(zeilen)
        for z in zeilen:
            if z["fahrzeitstufe"] != "basis":
                (ordner / z["protokoll"]).replace(ERGEBNISSE / z["protokoll"])
        tabelle.replace(ERGEBNISSE / tabelle.name)
    print(f"{len(zeilen)} Kombinationen geprueft, 0 Verstoesse.")


if __name__ == "__main__":
    main()
