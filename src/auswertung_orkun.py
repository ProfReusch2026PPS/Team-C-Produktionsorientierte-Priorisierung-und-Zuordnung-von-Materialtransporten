"""M5-Auswertung der drei Transportregeln aus vorhandenen Ereignisprotokollen.

Erzeugt eine reproduzierbare Kennzahlentabelle für Basisfall, Stressfall 1 und
Stressfall 2. Die Kennzahlen werden ausschließlich aus den CSV-Protokollen und
den zugehörigen Eingabedaten abgeleitet.
"""
import csv
from collections import defaultdict
from pathlib import Path

from .db import PROJEKT

REGELN = ("fifo", "gesamt", "produktion")
SZENARIEN = ("basisfall", "stressfall_1", "stressfall_2")


def _lies_csv(pfad):
    with Path(pfad).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def _zustandswert(text, name):
    for teil in (text or "").split():
        if teil.startswith(name + "="):
            return teil.split("=", 1)[1]
    return None


def kennzahlen(szenario, regel):
    protokoll = PROJEKT / "ergebnisse" / f"ereignisprotokoll_{regel}_{szenario}.csv"
    log = _lies_csv(protokoll)
    lieferungen = _lies_csv(PROJEKT / "data" / "testdaten" / szenario / "lieferungen.csv")
    bedarf = _lies_csv(PROJEKT / "data" / "testdaten" / szenario / "werkstueckbedarf.csv")
    fahrzeiten = _lies_csv(PROJEKT / "data" / "testdaten" / szenario / "fahrzeiten.csv")

    bereit = {x["id"]: int(x["bereit"]) for x in lieferungen}
    zuordnung = {}
    material = {}
    verpasst_material = 0
    verpasst_station = 0
    transportwartezeit = 0
    montage_starts = {}
    montage_enden = {}
    bindungsintervalle = defaultdict(list)
    aktive_bindung = {}

    for e in log:
        t = int(e["zeit"])
        art, ident, res = e["ereignis"], e["id"], e["ressource"]
        if art == "zuordnung":
            zuordnung[ident] = t
            aktive_bindung[res] = t
        elif art == "material_an_station":
            material[ident] = t
        elif art == "fahrzeug_frei" and res in aktive_bindung:
            bindungsintervalle[res].append((aktive_bindung.pop(res), t))
        elif art == "bearbeitung_verpasst":
            grund = _zustandswert(e["zustand"], "grund")
            if grund == "material":
                verpasst_material += 1
            elif grund == "station_belegt":
                verpasst_station += 1
        elif art == "transportwartezeit":
            transportwartezeit += int(_zustandswert(e["zustand"], "dauer") or 0)
        elif art == "montage_start":
            montage_starts[(ident, res)] = t
        elif art == "montage_ende":
            montage_enden[(ident, res)] = t

    # Leerfahrt: Zuordnung bis Ankunft am Abholort. Be-/Entladen sind in M5 = 0 s.
    leerfahrt = 0
    offene_zuordnung = {}
    for e in log:
        t = int(e["zeit"])
        if e["ereignis"] == "zuordnung":
            offene_zuordnung[(e["ressource"], e["id"])] = t
        elif e["ereignis"] == "ankunft_abholort":
            start = offene_zuordnung.pop((e["ressource"], e["id"]), None)
            if start is not None:
                leerfahrt += t - start

    # Transportwartezeit vor Zuordnung = Zuordnungszeit - Lieferbereitschaft.
    dispositionswartezeit = sum(zuordnung[lid] - t for lid, t in bereit.items() if lid in zuordnung)

    # Montageverzögerung gegenüber dem in der Eingabedatei gesetzten Bedarfstermin.
    bedarf_ab = {(b["werkstueck"], b["station"]): int(b["bedarf_ab"]) for b in bedarf}
    montageverzoegerung = sum(
        max(0, start - bedarf_ab[paar])
        for paar, start in montage_starts.items() if paar in bedarf_ab
    )

    letztes_ende = max(montage_enden.values()) if montage_enden else 0
    horizont = letztes_ende or max(int(e["zeit"]) for e in log)
    gebunden = sum(ende - start for ints in bindungsintervalle.values() for start, ende in ints)
    fahrzeuge = len({e["ressource"] for e in log if e["ressource"].startswith("R2")})
    auslastung = gebunden / (horizont * fahrzeuge) if horizont and fahrzeuge else 0

    return {
        "szenario": szenario,
        "regel": regel,
        "montageverzoegerung_summe_s": montageverzoegerung,
        "verpasst_material": verpasst_material,
        "verpasst_station_belegt": verpasst_station,
        "leerfahrt_summe_s": leerfahrt,
        "dispositionswartezeit_summe_s": dispositionswartezeit,
        "uebergabewartezeit_summe_s": transportwartezeit,
        "fahrzeugauslastung_prozent": round(auslastung * 100, 1),
        "letztes_montageende_s": letztes_ende,
        "montagen": len(montage_enden),
    }


def schreibe(ziel=None):
    zeilen = [kennzahlen(s, r) for s in SZENARIEN for r in REGELN]
    ziel = Path(ziel or PROJEKT / "ergebnisse" / "m5_regelvergleich.csv")
    with ziel.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=zeilen[0].keys(), delimiter=";")
        w.writeheader()
        w.writerows(zeilen)
    return ziel, zeilen


if __name__ == "__main__":
    ziel, zeilen = schreibe()
    for z in zeilen:
        print(z)
    print("Geschrieben:", ziel)
