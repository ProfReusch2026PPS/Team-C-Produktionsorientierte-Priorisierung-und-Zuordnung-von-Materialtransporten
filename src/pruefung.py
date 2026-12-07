"""Unabhängige Prüfung eines Ereignisprotokolls. Nutzt nur das Protokoll, nicht Planer oder Simulation.

Prüfregeln (Fundstellen und Erläuterung: docs/pruefprogramm.md):
  P1   Jede Lieferung wird höchstens einmal zugeordnet.
  P2   Kein Fahrzeug ist zwei Lieferungen gleichzeitig zugeordnet (Doppelbindung).
  P3   Material erreicht die Station erst nach der Zuordnung.
  P4   Zuordnung erst, nachdem die Lieferung bereit ist.
  P5   Übergabeplätze: höchstens KAPAZITAET Boxen gleichzeitig an einer Station.
  P6   Satzvollständigkeit und zulässiger Boxinhalt: Montage nur mit eigenem, unverbrauchtem
       Satz in einer Box an der Station; Box passt zur Station und hat genug Plätze.
  P7   Mengenbilanz: Verbrauch nur während der eigenen Montage, nur zulässige Teile aus der
       Montagebox, bei Montageende genau der Bedarf.
  P8   Vorgängerfolge: RASS1 -> RASS2 -> RASS3, Montageende nur nach Montagestart.
  P9   Stationsbelegung: höchstens eine Montage gleichzeitig je Station.
  P10  Weiterfahrt und Wiederkehr: Montage nur bei Ankunft, kein wartendes Werkstück,
       nach Weiterfahrt Wiederkehr nach UMLAUFZEIT.
  P11  Bindende Transporte: dasselbe Fahrzeug bis zur Station, Lieferung an die Zielstation.
  P12  Fahrzeugentzug nur im freien Zustand, während des Entzugs keine Zuordnung.

Regeln ohne passende Ereignisse im Protokoll werden als „nicht prüfbar“ gemeldet, nicht als Fehler.

Aufruf:  python -m src.pruefung [--protokoll pfad] [--umlaufzeit 150] | --selbsttest
"""
import argparse
import csv
from collections import defaultdict

from .db import PROJEKT

# ---------- Ereignisnamen (zentrale Stelle) ----------
# Transport: so in src/simulation.py protokolliert.
LIEFERBEREIT = "lieferbereit"                # id=Lieferung; zustand: ziel=RASSx [saetze=P1.1,P1.2]
ZUORDNUNG = "zuordnung"                      # id=Lieferung, ressource=Fahrzeug
BELADEN = "beladen"                          # id=Lieferung, ressource=Fahrzeug
ANKUNFT_ZIEL = "ankunft_ziel"                # id=Lieferung, ressource=Fahrzeug
MATERIAL_AN_STATION = "material_an_station"  # id=Lieferung, ressource=Fahrzeug; zustand: station=RASSx
FAHRZEUG_FREI = "fahrzeug_frei"              # id=Fahrzeug
# ANNAHME: Vorschläge für die Montage, mit Moritz noch abzustimmen (docs/pruefprogramm.md, Abschnitt 3).
BOX_ENTNOMMEN = "box_entnommen"              # id=Lieferung; zustand: station=RASSx
WERKSTUECK_ANKUNFT = "werkstueck_ankunft"    # id=Werkstück, ressource=Station
BEARBEITUNG_VERPASST = "bearbeitung_verpasst"  # id=Werkstück, ressource=Station; zustand: grund=material|station_belegt
WEITERFAHRT = "weiterfahrt"                  # id=Werkstück, ressource=Station
MONTAGE_START = "montage_start"              # id=Werkstück, ressource=Station; zustand: box=Lieferung
KOMPONENTE_VERBRAUCHT = "komponente_verbraucht"  # id=Werkstück, ressource=Station; zustand: box=Lieferung pno=813
MONTAGE_ENDE = "montage_ende"                # id=Werkstück, ressource=Station
FAHRZEUG_ENTZOGEN = "fahrzeug_entzogen"      # id=Fahrzeug
FAHRZEUG_ZURUECK = "fahrzeug_zurueck"        # id=Fahrzeug

# ---------- Parameter ----------
KAPAZITAET = 2        # Boxplätze je RASS, ergebnisse/parametertabelle.csv Zeilen 14-16
BOXPLAETZE = 8        # Positionen je Box (Box-Typ 29), MES tblboxdef PosCount
UMLAUFZEIT = 150      # s, ANNAHME W1 (docs/montage-rass2-boxinhalt-wiederkehr.md), bis Referenzpaket
# Komponenten je Werkstück und Station (PNo: Stück), siehe docs/pruefprogramm.md, Abschnitt 2
BEDARF = {"RASS1": {"800": 1, "814": 1}, "RASS2": {"813": 1, "811": 1}, "RASS3": {"831": 1}}
REIHENFOLGE = ["RASS1", "RASS2", "RASS3"]   # MES tblstepdef, WPNo 1000

REGELN = {
    "P5": (MATERIAL_AN_STATION,), "P6": (MONTAGE_START,), "P7": (MONTAGE_START,),
    "P8": (MONTAGE_START,), "P9": (MONTAGE_START,), "P10": (WERKSTUECK_ANKUNFT,),
    "P11": (ZUORDNUNG,), "P12": (FAHRZEUG_ENTZOGEN,),
}


def zustand(e):
    """'ziel=RASS2 saetze=P1.1,P1.2' -> {'ziel': 'RASS2', 'saetze': 'P1.1,P1.2'}"""
    return dict(t.split("=", 1) for t in (e.get("zustand") or "").split() if "=" in t)


def pruefe_bericht(log, umlaufzeit=UMLAUFZEIT, kapazitaet=KAPAZITAET, bedarf=BEDARF):
    """Gibt (fehler, nicht_pruefbar, offen) zurück."""
    fehler = []
    log = sorted(log, key=lambda e: float(e["zeit"]))
    vorhanden = {e["ereignis"] for e in log}
    nicht_pruefbar = [r for r, noetig in REGELN.items() if not any(n in vorhanden for n in noetig)]

    # Transport (P1-P4, P11, P12)
    bereit, zugeordnet, ziel, saetze = {}, defaultdict(list), {}, {}
    belegt, entzogen, geliefert = {}, set(), {}
    # Montage (P5-P10)
    boxen = defaultdict(set)              # station -> Lieferungen, die dort stehen
    box_station = {}
    satz_genutzt = set()                  # (werkstück, station)
    laufend = {}                          # station -> werkstück
    montage = {}                          # (werkstück, station) -> {"box":…, "verbrauch": {pno: n}}
    fertig = defaultdict(dict)            # werkstück -> station -> Endzeit
    ankunft = defaultdict(set)            # (werkstück, station) -> Ankunftszeiten
    erwartet_zurueck = {}                 # (werkstück, station) -> Zeitpunkt
    verpasst_bei = set()                  # (werkstück, station, zeit)
    weiter_bei = set()

    for e in log:
        t, ev, i, r, z = float(e["zeit"]), e["ereignis"], e["id"], e.get("ressource", ""), zustand(e)

        if ev == LIEFERBEREIT:
            bereit[i] = t
            ziel[i] = z.get("ziel")
            if "saetze" in z:
                saetze[i] = set(z["saetze"].split(","))
                st = ziel[i]
                plaetze = len(saetze[i]) * sum(bedarf.get(st, {}).values())
                if st not in bedarf:
                    fehler.append(f"P6: t={t:g} {i}: Box für unbekannte Station {st}")
                elif plaetze > BOXPLAETZE:
                    fehler.append(f"P6: t={t:g} {i}: {plaetze} Teile, Box hat nur {BOXPLAETZE} Plätze")

        elif ev == ZUORDNUNG:
            zugeordnet[i].append(r)
            if i not in bereit or bereit[i] > t:
                fehler.append(f"P4: {i} zugeordnet bei t={t}, aber nicht bereit")
            if r in belegt:
                fehler.append(f"P2: {r} bei t={t} doppelt gebunden ({belegt[r]} und {i})")
            if r in entzogen:
                fehler.append(f"P12: t={t:g} {i} an {r} zugeordnet, obwohl {r} entzogen ist")
            belegt[r] = i

        elif ev in (BELADEN, ANKUNFT_ZIEL, MATERIAL_AN_STATION):
            if zugeordnet.get(i) and r and r != zugeordnet[i][-1]:
                fehler.append(f"P11: t={t:g} {i}: {ev} mit {r}, gebunden war {zugeordnet[i][-1]}")
            if ev == MATERIAL_AN_STATION:
                geliefert[i] = t
                if not zugeordnet.get(i):
                    fehler.append(f"P3: {i} geliefert ohne Zuordnung")
                st = z.get("station")
                if ziel.get(i) and st and st != ziel[i]:
                    fehler.append(f"P11: t={t:g} {i} an {st} geliefert, Ziel war {ziel[i]}")
                st = st or ziel.get(i)
                boxen[st].add(i)
                box_station[i] = st
                if len(boxen[st]) > kapazitaet:
                    fehler.append(f"P5: t={t:g} {st}: {len(boxen[st])} Boxen, Kapazität {kapazitaet} ({sorted(boxen[st])})")

        elif ev == BOX_ENTNOMMEN:
            st = z.get("station") or box_station.get(i)
            if i not in boxen.get(st, set()):
                fehler.append(f"P5: t={t:g} {i} an {st} entnommen, stand dort aber nicht")
            boxen[st].discard(i)

        elif ev == FAHRZEUG_FREI:
            belegt.pop(r or i, None)

        elif ev == FAHRZEUG_ENTZOGEN:
            if i in belegt:
                fehler.append(f"P12: t={t:g} {i} entzogen, ist aber an {belegt[i]} gebunden")
            entzogen.add(i)

        elif ev == FAHRZEUG_ZURUECK:
            entzogen.discard(i)

        elif ev == WERKSTUECK_ANKUNFT:
            k = (i, r)
            ankunft[k].add(t)
            if k in erwartet_zurueck:
                soll = erwartet_zurueck.pop(k)
                if abs(t - soll) > 1e-9:
                    fehler.append(f"P10: t={t:g} {i} zurück an {r}, erwartet bei {soll:g} (Umlaufzeit {umlaufzeit} s)")

        elif ev == BEARBEITUNG_VERPASST:
            k = (i, r)
            if t not in ankunft[k]:
                fehler.append(f"P10: t={t:g} {i}: verpasste Bearbeitung an {r} ohne Ankunft")
            frei = r not in laufend
            satz_da = any(i in saetze.get(b, set()) for b in boxen.get(r, set())) and k not in satz_genutzt
            if frei and satz_da:
                fehler.append(f"P10: t={t:g} {i}: Bearbeitung an {r} verpasst, obwohl Station frei und Satz vorhanden")
            verpasst_bei.add((i, r, t))

        elif ev == WEITERFAHRT:
            k = (i, r)
            if (i, r, t) not in verpasst_bei:
                fehler.append(f"P10: t={t:g} {i}: Weiterfahrt an {r} ohne verpasste Bearbeitung")
            weiter_bei.add((i, r, t))
            erwartet_zurueck[k] = t + umlaufzeit

        elif ev == MONTAGE_START:
            k = (i, r)
            box = z.get("box")
            if t not in ankunft[k]:
                fehler.append(f"P10: t={t:g} {i}: Montage an {r} ohne Ankunft (wartendes Werkstück)")
            if (i, r, t) in verpasst_bei:
                fehler.append(f"P10: t={t:g} {i}: Montage an {r}, obwohl die Bearbeitung als verpasst protokolliert ist")
            if r in laufend:
                fehler.append(f"P9: t={t:g} {r} belegt durch {laufend[r]}, trotzdem Montage von {i}")
            if r in REIHENFOLGE and REIHENFOLGE.index(r) > 0:
                vor = REIHENFOLGE[REIHENFOLGE.index(r) - 1]
                if fertig[i].get(vor, float("inf")) > t:
                    fehler.append(f"P8: t={t:g} {i}: Montage an {r} vor Abschluss an {vor}")
            if not box or box not in boxen.get(r, set()):
                fehler.append(f"P6: t={t:g} {i}: Montage an {r} ohne Box an der Station (box={box})")
            elif box in saetze and i not in saetze[box]:
                fehler.append(f"P6: t={t:g} {i}: Box {box} enthält keinen Satz für {i}")
            if k in satz_genutzt:
                fehler.append(f"P6: t={t:g} {i}: Satz an {r} bereits verbraucht (zweite Montage)")
            satz_genutzt.add(k)
            laufend[r] = i
            montage[k] = {"box": box, "verbrauch": defaultdict(int)}

        elif ev == KOMPONENTE_VERBRAUCHT:
            k = (i, r)
            if laufend.get(r) != i or k not in montage:
                fehler.append(f"P7: t={t:g} {i}: Verbrauch an {r} außerhalb der eigenen Montage")
                continue
            pno = z.get("pno")
            if pno not in bedarf.get(r, {}):
                fehler.append(f"P7: t={t:g} {i}: Teil {pno} an {r} nicht zulässig (Bedarf {bedarf.get(r)})")
            if z.get("box") and z["box"] != montage[k]["box"]:
                fehler.append(f"P7: t={t:g} {i}: Teil aus {z['box']}, Montage nutzt {montage[k]['box']}")
            montage[k]["verbrauch"][pno] += 1

        elif ev == MONTAGE_ENDE:
            k = (i, r)
            if laufend.get(r) != i or k not in montage:
                fehler.append(f"P8: t={t:g} {i}: Montageende an {r} ohne Montagestart")
                continue
            ist = {p: n for p, n in montage[k]["verbrauch"].items() if n}
            if ist != bedarf.get(r, {}):
                fehler.append(f"P7: t={t:g} {i} an {r}: verbraucht {ist}, Bedarf {bedarf.get(r)}")
            del laufend[r]
            fertig[i][r] = t

    for i, fz in zugeordnet.items():
        if len(fz) > 1:
            fehler.append(f"P1: {i} mehrfach zugeordnet ({fz})")

    offen = [f"Lieferung {i} bereit, nicht geliefert" for i in bereit if i not in geliefert]
    offen += [f"Montage {i} an {r} läuft noch" for r, i in laufend.items()]
    offen += [f"Werkstück {i} nach Weiterfahrt an {r} nicht zurückgekehrt (erwartet {t:g} s)"
              for (i, r), t in erwartet_zurueck.items()]
    offen += [f"Fahrzeug {f} noch entzogen" for f in sorted(entzogen)]
    return fehler, nicht_pruefbar, offen


def pruefe(log, **kw):
    """Wie bisher: nur die Liste der Verstöße."""
    return pruefe_bericht(log, **kw)[0]


def _e(zeit, ereignis, id_, ressource="", zustand=""):
    return {"zeit": zeit, "ereignis": ereignis, "id": id_, "ressource": ressource, "zustand": zustand}


def _korrekter_ablauf():
    """Ein Werkstück durch RASS1 und RASS2, an RASS2 erst verpasst (Material fehlt), dann Wiederkehr."""
    return [
        _e(0, LIEFERBEREIT, "L1", zustand="ziel=RASS1 saetze=W1"),
        _e(0, ZUORDNUNG, "L1", "R1"),
        _e(50, MATERIAL_AN_STATION, "L1", "R1", "station=RASS1"),
        _e(50, FAHRZEUG_FREI, "R1", "R1"),
        _e(60, WERKSTUECK_ANKUNFT, "W1", "RASS1"),
        _e(60, MONTAGE_START, "W1", "RASS1", "box=L1"),
        _e(80, KOMPONENTE_VERBRAUCHT, "W1", "RASS1", "box=L1 pno=800"),
        _e(100, KOMPONENTE_VERBRAUCHT, "W1", "RASS1", "box=L1 pno=814"),
        _e(196, MONTAGE_ENDE, "W1", "RASS1"),
        _e(196, BOX_ENTNOMMEN, "L1", zustand="station=RASS1"),
        _e(200, LIEFERBEREIT, "L2", zustand="ziel=RASS2 saetze=W1"),
        _e(250, WERKSTUECK_ANKUNFT, "W1", "RASS2"),
        _e(250, BEARBEITUNG_VERPASST, "W1", "RASS2", "grund=material"),
        _e(250, WEITERFAHRT, "W1", "RASS2"),
        _e(260, ZUORDNUNG, "L2", "R1"),
        _e(340, MATERIAL_AN_STATION, "L2", "R1", "station=RASS2"),
        _e(340, FAHRZEUG_FREI, "R1", "R1"),
        _e(400, WERKSTUECK_ANKUNFT, "W1", "RASS2"),
        _e(400, MONTAGE_START, "W1", "RASS2", "box=L2"),
        _e(420, KOMPONENTE_VERBRAUCHT, "W1", "RASS2", "box=L2 pno=813"),
        _e(450, KOMPONENTE_VERBRAUCHT, "W1", "RASS2", "box=L2 pno=811"),
        _e(521, MONTAGE_ENDE, "W1", "RASS2"),
        _e(530, FAHRZEUG_ENTZOGEN, "R1", "R1"),
        _e(600, FAHRZEUG_ZURUECK, "R1", "R1"),
    ]


def _ersetze(log, index, **neu):
    log = [dict(e) for e in log]
    log[index].update(neu)
    return log


def selbsttest():
    """Absichtlich fehlerhafte Protokolle: Die Prüfung muss jeden Fehler erkennen."""
    ok = [
        {"zeit": 0, "ereignis": "lieferbereit", "id": "L1", "ressource": ""},
        {"zeit": 0, "ereignis": "zuordnung", "id": "L1", "ressource": "R1"},
        {"zeit": 50, "ereignis": "material_an_station", "id": "L1", "ressource": "R1"},
        {"zeit": 50, "ereignis": "fahrzeug_frei", "id": "R1", "ressource": "R1"},
    ]
    k = _korrekter_ablauf()
    i = {(e["ereignis"], e["id"], e["zeit"]): n for n, e in enumerate(k)}
    faelle = {
        "korrekt (Transport)": (ok, None),
        "korrekt (Montage mit Wiederkehr)": (k, None),
        "Doppelbindung": (ok[:2] + [{"zeit": 1, "ereignis": "lieferbereit", "id": "L2", "ressource": ""},
                                    {"zeit": 1, "ereignis": "zuordnung", "id": "L2", "ressource": "R1"}], "P2"),
        "Zuordnung vor Bereitschaft": ([{"zeit": 0, "ereignis": "zuordnung", "id": "L1", "ressource": "R1"},
                                        {"zeit": 5, "ereignis": "lieferbereit", "id": "L1", "ressource": ""}], "P4"),
        "Lieferung ohne Zuordnung": ([{"zeit": 0, "ereignis": "lieferbereit", "id": "L1", "ressource": ""},
                                      {"zeit": 9, "ereignis": "material_an_station", "id": "L1", "ressource": "R1"}], "P3"),
        "Übergabeplatz überfüllt": ([_e(0, LIEFERBEREIT, f"L{n}", zustand="ziel=RASS1") for n in (1, 2, 3)]
                                    + [_e(n, ZUORDNUNG, f"L{n}", f"R{n}") for n in (1, 2, 3)]
                                    + [_e(50 + n, MATERIAL_AN_STATION, f"L{n}", f"R{n}", "station=RASS1") for n in (1, 2, 3)],
                                    "P5"),
        "Box zu voll": ([_e(0, LIEFERBEREIT, "L1", zustand="ziel=RASS2 saetze=A,B,C,D,E")], "P6"),
        "Montage ohne eigenen Satz": (_ersetze(k, 0, zustand="ziel=RASS1 saetze=W9"), "P6"),
        "Falsches Teil verbraucht": (_ersetze(k, i[(KOMPONENTE_VERBRAUCHT, "W1", 420)], zustand="box=L2 pno=800"), "P7"),
        "Teil fehlt bei Montageende": ([e for n, e in enumerate(k) if n != i[(KOMPONENTE_VERBRAUCHT, "W1", 450)]], "P7"),
        "Vorgänger nicht abgeschlossen": (_ersetze(k, i[(MONTAGE_ENDE, "W1", 196)], zeit=420), "P8"),
        "Station doppelt belegt": (k[:i[(MONTAGE_START, "W1", 60)] + 1]
                                   + [_e(60, WERKSTUECK_ANKUNFT, "W2", "RASS1"),
                                      _e(60, MONTAGE_START, "W2", "RASS1", "box=L1")], "P9"),
        "Werkstück wartet an Station": (_ersetze(k, i[(MONTAGE_START, "W1", 400)], zeit=401), "P10"),
        "Wiederkehr zu früh": (_ersetze(_ersetze(k, i[(WERKSTUECK_ANKUNFT, "W1", 400)], zeit=380),
                                        i[(MONTAGE_START, "W1", 400)], zeit=380), "P10"),
        "Lieferung an falsche Station": (_ersetze(k, i[(MATERIAL_AN_STATION, "L2", 340)], zustand="station=RASS3"), "P11"),
        "Lieferung mit anderem Fahrzeug": (_ersetze(k, i[(MATERIAL_AN_STATION, "L2", 340)], ressource="R2"), "P11"),
        "Entzug eines gebundenen Fahrzeugs": (_ersetze(k, i[(FAHRZEUG_ENTZOGEN, "R1", 530)], zeit=270), "P12"),
    }
    alles_ok = True
    for name, (log, erwartet) in faelle.items():
        f = pruefe(log)
        erkannt = (not f) if erwartet is None else any(x.startswith(erwartet + ":") for x in f)
        alles_ok &= erkannt
        print(f"{'OK ' if erkannt else 'FEHLER'}  {name:36s} {f or 'keine Verstöße'}")
    print("\nSelbsttest bestanden." if alles_ok else "\nSelbsttest NICHT bestanden.")
    return alles_ok


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--protokoll", default=str(PROJEKT / "ergebnisse" / "ereignisprotokoll_fifo_konkurrenz.csv"))
    p.add_argument("--umlaufzeit", type=float, default=UMLAUFZEIT,
                   help="Umlaufzeit bei Weiterfahrt in s (Standard: ANNAHME W1, bis Referenzpaket)")
    p.add_argument("--selbsttest", action="store_true")
    args = p.parse_args()
    if args.selbsttest:
        return selbsttest()
    with open(args.protokoll, encoding="utf-8-sig") as f:
        log = list(csv.DictReader(f, delimiter=";"))
    fehler, nicht_pruefbar, offen = pruefe_bericht(log, umlaufzeit=args.umlaufzeit)
    print("\n".join(fehler) if fehler else f"Keine Verstöße in {args.protokoll}")
    if nicht_pruefbar:
        print(f"Nicht prüfbar (keine passenden Ereignisse im Protokoll): {', '.join(nicht_pruefbar)}")
    if offen:
        print("Offen am Laufende:\n  " + "\n  ".join(offen))


if __name__ == "__main__":
    main()
