"""Unabhängige Prüfung eines Ereignisprotokolls. Nutzt nur das Protokoll, nicht Planer oder Simulation.

Prüfregeln (Fundstellen und Erläuterung: docs/pruefprogramm.md):
  P1   Jede Lieferung wird höchstens einmal zugeordnet.
  P2   Kein Fahrzeug ist zwei Lieferungen gleichzeitig zugeordnet (Doppelbindung).
  P3   Material erreicht die Station erst nach der Zuordnung.
  P4   Zuordnung erst, nachdem die Lieferung bereit ist.
  P5   Übergabeplätze: höchstens KAPAZITAET Boxen gleichzeitig an einer Station. Ein Platz wird frei
       bei box_entnommen; fehlt dieses Ereignis, sobald alle Sätze der Box verbraucht sind (ANNAHME).
       Ohne box_entnommen und ohne Satzangabe für alle Boxen nur „bedingt prüfbar“.
       box_entnommen nicht, solange eine Montage aus dieser Box läuft (Referenzpaket A06, Variante B).
  P6   Satzvorhandensein und Boxbelegung: Montage nur, wenn eine Box mit einem Satz für das
       Werkstück an der Station steht und der Satz noch nicht verbraucht ist; Box passt zur Station
       und hat genug Plätze (Anzahl). Ein unvollständiger Satz (inhalt.<Werkstück> in lieferbereit)
       gilt als nicht vorhanden. Teilenummern prüft P7.
  P7   Mengenbilanz: je Montage genau der Bedarf (Teilenummer und Anzahl), nur aus der Montagebox,
       nur während der eigenen Montage; je Box Verbrauch höchstens Zugang (Rest = offen).
  P8   Vorgängerfolge: RASS1 -> RASS2 -> RASS3, Montageende nur nach Montagestart; keine Ankunft
       an einer anderen Station, solange die Montage des Werkstücks läuft.
  P9   Stationsbelegung: höchstens eine Montage gleichzeitig je Station.
  P10  Weiterfahrt und Wiederkehr: Montage nur bei Ankunft (kein wartendes Werkstück); verpasste
       Bearbeitung nur bei Ankunft und mit zutreffendem Grund (material, station_belegt, vorgaenger);
       danach Weiterfahrt; Wiederkehr nach UMLAUFZEIT der Station (falls bekannt). Grund „vorgaenger“
       an einer Station ohne bekannten Vorgänger (RASS1) ist „nicht prüfbar“, kein Fehler.
  P11  Bindende Transporte: Abholung, Beladen, Ankunft und Lieferung mit dem zugeordneten Fahrzeug,
       Lieferung an die Zielstation.
  P12  Fahrzeugentzug nur im freien Zustand, während des Entzugs keine Zuordnung.

Regeln ohne passende Ereignisse im Protokoll werden als „nicht prüfbar“ gemeldet, nicht als Fehler.

Aufruf:  python -m src.pruefung [--protokoll pfad] [--umlaufzeit RASS2=195 ...] | --selbsttest
"""
import argparse
import csv
from collections import Counter, defaultdict

from .db import PROJEKT

# ---------- Ereignisnamen (zentrale Stelle) ----------
# Transport und Montage: so in src/simulation.py protokolliert (Montage: Branch moritz/simpy-modell-versuchslaeufe, T1).
LIEFERBEREIT = "lieferbereit"                # id=Lieferung; zustand: ziel=RASSx [saetze=P1.1,P1.2]
ZUORDNUNG = "zuordnung"                      # id=Lieferung, ressource=Fahrzeug
ANKUNFT_ABHOLORT = "ankunft_abholort"        # id=Lieferung, ressource=Fahrzeug; zustand: pos=…
BELADEN = "beladen"                          # id=Lieferung, ressource=Fahrzeug
ANKUNFT_ZIEL = "ankunft_ziel"                # id=Lieferung, ressource=Fahrzeug; zustand: pos=…
MATERIAL_AN_STATION = "material_an_station"  # id=Lieferung, ressource=Fahrzeug; zustand: station=RASSx
FAHRZEUG_FREI = "fahrzeug_frei"              # id=Fahrzeug
WERKSTUECK_ANKUNFT = "werkstueck_ankunft"    # id=Werkstück, ressource=Station
MONTAGE_START = "montage_start"              # id=Werkstück, ressource=Station; zustand: box=Lieferung
KOMPONENTE_VERBRAUCHT = "komponente_verbraucht"  # id=Werkstück, ressource=Station; zustand: box=Lieferung pno=813
MONTAGE_ENDE = "montage_ende"                # id=Werkstück, ressource=Station
# Vorschläge für noch nicht simulierte Ereignisse (docs/pruefprogramm.md, Abschnitt 3).
# Andere Namen übernimmt die Prüfung: nur hier ändern.
BOX_ENTNOMMEN = "box_entnommen"              # optional; id=Lieferung; zustand: station=RASSx
BEARBEITUNG_VERPASST = "bearbeitung_verpasst"  # id=Werkstück, ressource=Station; zustand: grund=material|station_belegt|vorgaenger
WEITERFAHRT = "weiterfahrt"                  # id=Werkstück, ressource=Station
FAHRZEUG_ENTZOGEN = "fahrzeug_entzogen"      # id=Fahrzeug
FAHRZEUG_ZURUECK = "fahrzeug_zurueck"        # id=Fahrzeug
GRUENDE = ("material", "station_belegt", "vorgaenger")

# ---------- Parameter ----------
KAPAZITAET = 2        # Boxplätze je RASS, ergebnisse/parametertabelle.csv (boxplaetze_RASS1 bis _RASS3)
BOXPLAETZE = 8        # Positionen je Box (Box-Typ 29), MES tblboxdef PosCount
# Umlaufzeit je Station in s. ANNAHME W1 (docs/montage-rass2-boxinhalt-wiederkehr.md): RASS1, RASS2 und RASS3
# liegen auf derselben geschlossenen Schleife, eine Runde ist von jeder Station aus gleich lang.
# Spanne 150–195 s bis zur Klärung des Wegs an Station 10 (W2); als Modellgrundlage festgelegt in
# docs/referenzpaket-team-c.md, A08. Für Modelltests mit eigener Testvorgabe überschreiben, z. B. T2: --umlaufzeit RASS1=20.
UMLAUFZEIT = {"RASS1": 150, "RASS2": 150, "RASS3": 150}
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


def pruefe_bericht(log, umlaufzeit=None, kapazitaet=KAPAZITAET, bedarf=BEDARF):
    """Gibt (fehler, nicht_pruefbar, offen) zurück."""
    umlaufzeit = UMLAUFZEIT if umlaufzeit is None else umlaufzeit
    fehler = []
    log = sorted(log, key=lambda e: float(e["zeit"]))
    vorhanden = {e["ereignis"] for e in log}
    nicht_pruefbar = [r for r, noetig in REGELN.items() if not any(n in vorhanden for n in noetig)]
    p5 = p5_modus(log)
    p5_aktiv = p5 in ("box_entnommen", "saetze")
    if p5 == "bedingt":
        nicht_pruefbar.append("P5 (bedingt: weder box_entnommen noch Satzangabe für alle Boxen, Plätze werden nie frei)")
    ohne_umlauf, vorgaenger_unbekannt = set(), set()

    # Transport (P1-P4, P11, P12)
    bereit, zugeordnet, ziel, saetze = {}, defaultdict(list), {}, {}
    belegt, entzogen, geliefert = {}, set(), {}
    # Montage (P5-P10)
    boxen = defaultdict(set)              # station -> Lieferungen, die dort stehen
    box_station = {}
    zugang = defaultdict(lambda: defaultdict(int))     # box -> pno -> Stück (aus saetze × Bedarf)
    box_verbrauch = defaultdict(lambda: defaultdict(int))
    satz_genutzt = set()                  # (werkstück, station)
    laufend = {}                          # station -> werkstück
    montage = {}                          # (werkstück, station) -> {"box":…, "verbrauch": {pno: n}}
    fertig = defaultdict(dict)            # werkstück -> station -> Endzeit
    ankunft = defaultdict(set)            # (werkstück, station) -> Ankunftszeiten
    erwartet_zurueck = {}                 # (werkstück, station) -> Zeitpunkt
    verpasst_bei = set()                  # (werkstück, station, zeit)

    def vorgaenger_bekannt(st):
        return st in REIHENFOLGE and REIHENFOLGE.index(st) > 0

    def vorgaenger_fertig(w, st, t):
        if st in REIHENFOLGE and REIHENFOLGE.index(st) > 0:
            vor = REIHENFOLGE[REIHENFOLGE.index(st) - 1]
            return fertig[w].get(vor, float("inf")) <= t
        return True

    unvollstaendige_saetze = set()

    def satz_da(w, st):
        return (w, st) not in satz_genutzt and any(
            w in saetze.get(b, set()) and (b, w) not in unvollstaendige_saetze
            for b in boxen.get(st, set())
        )

    for e in log:
        t, ev, i, r, z = float(e["zeit"]), e["ereignis"], e["id"], e.get("ressource", ""), zustand(e)

        if ev == LIEFERBEREIT:
            bereit[i] = t
            ziel[i] = z.get("ziel")
            if "saetze" in z:
                saetze[i] = set(z["saetze"].split(","))
                st = ziel[i]
                if st not in bedarf:
                    fehler.append(f"P6: t={t:g} {i}: Box für unbekannte Station {st}")
                else:
                    soll = Counter(bedarf[st])
                    for w in saetze[i]:
                        angabe = z.get(f"inhalt.{w}")
                        ist = soll if angabe is None else Counter(filter(None, angabe.split(",")))
                        if soll - ist:
                            unvollstaendige_saetze.add((i, w))
                        for pno, n in ist.items():
                            zugang[i][pno] += n
                    plaetze = sum(zugang[i].values())
                    if plaetze > BOXPLAETZE:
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

        elif ev in (ANKUNFT_ABHOLORT, BELADEN, ANKUNFT_ZIEL, MATERIAL_AN_STATION):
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
                if p5_aktiv and len(boxen[st]) > kapazitaet:
                    fehler.append(f"P5: t={t:g} {st}: {len(boxen[st])} Boxen, Kapazität {kapazitaet} ({sorted(boxen[st])})")

        elif ev == BOX_ENTNOMMEN:
            st = z.get("station") or box_station.get(i)
            if i not in boxen.get(st, set()):
                fehler.append(f"P5: t={t:g} {i} an {st} entnommen, stand dort aber nicht")
            # Referenzpaket A06 (Variante B): Platz erst nach dem letzten montage_ende aus der Box frei
            w = laufend.get(st)
            if w is not None and montage.get((w, st), {}).get("box") == i:
                fehler.append(f"P5: t={t:g} {i} an {st} entnommen, während die Montage von {w} aus dieser Box läuft")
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
            for st, werkstueck in laufend.items():
                if werkstueck == i and st != r:
                    fehler.append(f"P8: t={t:g} {i}: Ankunft an {r} während der Montage an {st}")
            k = (i, r)
            ankunft[k].add(t)
            if k in erwartet_zurueck:
                soll = erwartet_zurueck.pop(k)
                if abs(t - soll) > 1e-9:
                    fehler.append(f"P10: t={t:g} {i} zurück an {r}, erwartet bei {soll:g} (Umlaufzeit {umlaufzeit[r]:g} s)")

        elif ev == BEARBEITUNG_VERPASST:
            k = (i, r)
            if t not in ankunft[k]:
                fehler.append(f"P10: t={t:g} {i}: verpasste Bearbeitung an {r} ohne Ankunft")
            gilt = {"material": not satz_da(i, r), "station_belegt": r in laufend,
                    "vorgaenger": not vorgaenger_fertig(i, r, t)}
            grund = z.get("grund")
            if grund == "vorgaenger" and not vorgaenger_bekannt(r):
                vorgaenger_unbekannt.add(r)      # Vorgänger nicht im Protokoll: nicht prüfbar
            elif not any(gilt.values()):
                fehler.append(f"P10: t={t:g} {i}: Bearbeitung an {r} verpasst, obwohl Satz da, Station frei und Vorgänger fertig")
            elif grund and grund not in GRUENDE:
                fehler.append(f"P10: t={t:g} {i}: unbekannter Grund '{grund}' (zulässig: {', '.join(GRUENDE)})")
            elif grund and not gilt[grund]:
                zutreffend = [g for g, ja in gilt.items() if ja]
                fehler.append(f"P10: t={t:g} {i}: Grund '{grund}' trifft an {r} nicht zu (zutreffend: {', '.join(zutreffend)})")
            verpasst_bei.add((i, r, t))

        elif ev == WEITERFAHRT:
            k = (i, r)
            if (i, r, t) not in verpasst_bei:
                fehler.append(f"P10: t={t:g} {i}: Weiterfahrt an {r} ohne verpasste Bearbeitung")
            if r in umlaufzeit:
                erwartet_zurueck[k] = t + umlaufzeit[r]
            else:
                ohne_umlauf.add(r)

        elif ev == MONTAGE_START:
            k = (i, r)
            box = z.get("box")
            if t not in ankunft[k]:
                fehler.append(f"P10: t={t:g} {i}: Montage an {r} ohne Ankunft (wartendes Werkstück)")
            if (i, r, t) in verpasst_bei:
                fehler.append(f"P10: t={t:g} {i}: Montage an {r}, obwohl die Bearbeitung als verpasst protokolliert ist")
            if r in laufend:
                fehler.append(f"P9: t={t:g} {r} belegt durch {laufend[r]}, trotzdem Montage von {i}")
            if not vorgaenger_fertig(i, r, t):
                fehler.append(f"P8: t={t:g} {i}: Montage an {r} vor Abschluss an {REIHENFOLGE[REIHENFOLGE.index(r) - 1]}")
            if not box or box not in boxen.get(r, set()):
                fehler.append(f"P6: t={t:g} {i}: Montage an {r} ohne Box an der Station (box={box})")
            elif box in saetze and i not in saetze[box]:
                fehler.append(f"P6: t={t:g} {i}: Box {box} enthält keinen Satz für {i}")
            elif (box, i) in unvollstaendige_saetze:
                fehler.append(f"P6: t={t:g} {i}: unvollständiger Materialsatz in Box {box}")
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
            box = z.get("box") or montage[k]["box"]
            if pno not in bedarf.get(r, {}):
                fehler.append(f"P7: t={t:g} {i}: Teil {pno} an {r} nicht zulässig (Bedarf {bedarf.get(r)})")
            if box != montage[k]["box"]:
                fehler.append(f"P7: t={t:g} {i}: Teil aus {box}, Montage nutzt {montage[k]['box']}")
            montage[k]["verbrauch"][pno] += 1
            box_verbrauch[box][pno] += 1
            if box in zugang and box_verbrauch[box][pno] > zugang[box].get(pno, 0):
                fehler.append(f"P7: t={t:g} Box {box}: {box_verbrauch[box][pno]}× {pno} verbraucht, "
                              f"Zugang nur {zugang[box].get(pno, 0)}×")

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
            box = montage[k]["box"]
            # ANNAHME (nur ohne box_entnommen): Platz frei, sobald alle Sätze der Box verbraucht sind
            if p5 == "saetze" and box in saetze and all(r in fertig[w] for w in saetze[box]):
                boxen[r].discard(box)

    for i, fz in zugeordnet.items():
        if len(fz) > 1:
            fehler.append(f"P1: {i} mehrfach zugeordnet ({fz})")
    if ohne_umlauf:
        nicht_pruefbar.append(f"P10 Wiederkehr an {', '.join(sorted(ohne_umlauf))} (keine Umlaufzeit festgelegt)")
    if vorgaenger_unbekannt:
        nicht_pruefbar.append(f"P10 Grund „vorgaenger“ an {', '.join(sorted(vorgaenger_unbekannt))} "
                              "(kein Vorgänger im Protokoll bekannt)")

    offen = [f"Lieferung {i} bereit, nicht geliefert" for i in bereit if i not in geliefert]
    offen += [f"Montage {i} an {r} läuft noch" for r, i in laufend.items()]
    offen += [f"Werkstück {i} nach Weiterfahrt an {r} nicht zurückgekehrt (erwartet {t:g} s)"
              for (i, r), t in erwartet_zurueck.items()]
    offen += [f"Fahrzeug {f} noch entzogen" for f in sorted(entzogen)]
    for box, zu in zugang.items():
        rest = {p: n - box_verbrauch[box][p] for p, n in zu.items() if n - box_verbrauch[box][p] > 0}
        if rest and box in geliefert:
            offen.append(f"Box {box}: Restmaterial {rest} (Zugang = Verbrauch + Rest)")
    return fehler, nicht_pruefbar, offen


def p5_modus(log):
    """Wie P5 Plätze freigibt: 'box_entnommen' (Ereignis), 'saetze' (ANNAHME: frei nach letztem Satz),
    'bedingt' (Plätze werden nie frei) oder None (keine Lieferung an eine Station)."""
    ev = {e["ereignis"] for e in log}
    if MATERIAL_AN_STATION not in ev:
        return None
    if BOX_ENTNOMMEN in ev:
        return "box_entnommen"
    mit_saetze = {e["id"] for e in log if e["ereignis"] == LIEFERBEREIT and "saetze" in zustand(e)}
    geliefert = {e["id"] for e in log if e["ereignis"] == MATERIAL_AN_STATION}
    return "saetze" if geliefert <= mit_saetze else "bedingt"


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
        _e(0, ANKUNFT_ABHOLORT, "L1", "R1", "pos=PICKSORT"),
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
        _e(300, ANKUNFT_ABHOLORT, "L2", "R1", "pos=PICKSORT"),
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
    """Absichtlich fehlerhafte Protokolle: Die Prüfung muss genau die erwarteten Regeln auslösen."""
    ok = [
        {"zeit": 0, "ereignis": "lieferbereit", "id": "L1", "ressource": ""},
        {"zeit": 0, "ereignis": "zuordnung", "id": "L1", "ressource": "R1"},
        {"zeit": 50, "ereignis": "material_an_station", "id": "L1", "ressource": "R1"},
        {"zeit": 50, "ereignis": "fahrzeug_frei", "id": "R1", "ressource": "R1"},
    ]
    k = _korrekter_ablauf()
    i = {(e["ereignis"], e["id"], e["zeit"]): n for n, e in enumerate(k)}
    nach = lambda ereignis, id_, zeit: i[(ereignis, id_, zeit)] + 1     # Einfügeposition hinter einem Ereignis
    einf = lambda log, pos, *neu: log[:pos] + list(neu) + log[pos:]
    drei = [_e(0, LIEFERBEREIT, f"L{n}", zustand="ziel=RASS1") for n in (1, 2, 3)] \
        + [_e(n, ZUORDNUNG, f"L{n}", f"R{n}") for n in (1, 2, 3)] \
        + [_e(50 + n, MATERIAL_AN_STATION, f"L{n}", f"R{n}", "station=RASS1") for n in (1, 2, 3)]

    def platz(bis_ende):
        """RASS1, 2 Plätze, kein box_entnommen: L3 kommt nach (True) oder vor (False) dem letzten Satz von L1."""
        t3 = 300 if bis_ende else 150
        log = [_e(0, LIEFERBEREIT, f"L{n}", zustand=f"ziel=RASS1 saetze=W{n}") for n in (1, 2, 3)]
        log += [_e(n, ZUORDNUNG, f"L{n}", f"R{n}") for n in (1, 2)]
        log += [_e(50 + n, MATERIAL_AN_STATION, f"L{n}", f"R{n}", "station=RASS1") for n in (1, 2)]
        log += [_e(60, WERKSTUECK_ANKUNFT, "W1", "RASS1"), _e(60, MONTAGE_START, "W1", "RASS1", "box=L1"),
                _e(60, KOMPONENTE_VERBRAUCHT, "W1", "RASS1", "box=L1 pno=800"),
                _e(60, KOMPONENTE_VERBRAUCHT, "W1", "RASS1", "box=L1 pno=814"),
                _e(196, MONTAGE_ENDE, "W1", "RASS1"),
                _e(t3 - 50, ZUORDNUNG, "L3", "R3"), _e(t3, MATERIAL_AN_STATION, "L3", "R3", "station=RASS1")]
        return log
    faelle = {
        # korrekte Abläufe: keine Verstöße
        "korrekt (Transport)": (ok, set()),
        "korrekt (Montage mit Wiederkehr)": (k, set()),
        "korrekt (verpasst wegen Vorgänger)": (einf(_ersetze(k, i[(LIEFERBEREIT, "L2", 200)], zustand="ziel=RASS2 saetze=W1,W2"),
                                                    nach(MATERIAL_AN_STATION, "L2", 340),
                                                    _e(345, WERKSTUECK_ANKUNFT, "W2", "RASS2"),
                                                    _e(345, BEARBEITUNG_VERPASST, "W2", "RASS2", "grund=vorgaenger"),
                                                    _e(345, WEITERFAHRT, "W2", "RASS2")), set()),
        "korrekt (Plätze nie frei: P5 bedingt)": (drei, set()),
        "korrekt (Platz frei nach letztem Satz)": (platz(bis_ende=True), set()),
        "korrekt (Grund vorgaenger an RASS1 nicht prüfbar)": (
            [_e(0, LIEFERBEREIT, "L1", zustand="ziel=RASS1 saetze=W1"), _e(0, ZUORDNUNG, "L1", "R1"),
             _e(15, MATERIAL_AN_STATION, "L1", "R1", "station=RASS1"), _e(15, FAHRZEUG_FREI, "R1", "R1"),
             _e(20, WERKSTUECK_ANKUNFT, "W1", "RASS1"),
             _e(20, BEARBEITUNG_VERPASST, "W1", "RASS1", "grund=vorgaenger"),
             _e(20, WEITERFAHRT, "W1", "RASS1")], set()),
        "korrekt (verpasst wegen unvollständigem Satz)": (
            [_e(0, LIEFERBEREIT, "L1", zustand="ziel=RASS1 saetze=W1 inhalt.W1=800"), _e(0, ZUORDNUNG, "L1", "R1"),
             _e(15, MATERIAL_AN_STATION, "L1", "R1", "station=RASS1"), _e(15, FAHRZEUG_FREI, "R1", "R1"),
             _e(20, WERKSTUECK_ANKUNFT, "W1", "RASS1"),
             _e(20, BEARBEITUNG_VERPASST, "W1", "RASS1", "grund=material"),
             _e(20, WEITERFAHRT, "W1", "RASS1")], set()),
        # je ein Verstoß
        "Mehrfachzuordnung": (ok[:2] + [_e(1, ZUORDNUNG, "L1", "R2")] + [dict(ok[2], ressource="R2")], {"P1"}),
        "Doppelbindung": (ok[:2] + [{"zeit": 1, "ereignis": "lieferbereit", "id": "L2", "ressource": ""},
                                    {"zeit": 1, "ereignis": "zuordnung", "id": "L2", "ressource": "R1"}], {"P2"}),
        "Lieferung ohne Zuordnung": ([{"zeit": 0, "ereignis": "lieferbereit", "id": "L1", "ressource": ""},
                                      {"zeit": 9, "ereignis": "material_an_station", "id": "L1", "ressource": "R1"}], {"P3"}),
        "Zuordnung vor Bereitschaft": ([{"zeit": 0, "ereignis": "zuordnung", "id": "L1", "ressource": "R1"},
                                        {"zeit": 5, "ereignis": "lieferbereit", "id": "L1", "ressource": ""}], {"P4"}),
        "Übergabeplatz überfüllt": (drei + [_e(60, BOX_ENTNOMMEN, "L1", zustand="station=RASS1")], {"P5"}),
        "Übergabeplatz überfüllt (ohne box_entnommen)": (platz(bis_ende=False), {"P5"}),
        "Box entnommen vor Montageende": (_ersetze(k, i[(BOX_ENTNOMMEN, "L1", 196)], zeit=150), {"P5"}),
        "Box zu voll": ([_e(0, LIEFERBEREIT, "L1", zustand="ziel=RASS2 saetze=A,B,C,D,E")], {"P6"}),
        "Montage ohne eigenen Satz": (_ersetze(k, 0, zustand="ziel=RASS1 saetze=W9"), {"P6"}),
        # bis zum Montagestart: danach folgt P7 (Verbrauch über Zugang oder Bedarf nicht erfüllt) zwangsläufig
        "Montage mit unvollständigem Satz": (_ersetze(k[:i[(MONTAGE_START, "W1", 60)] + 1], 0,
                                                      zustand="ziel=RASS1 saetze=W1 inhalt.W1=800"), {"P6"}),
        "Falsches Teil verbraucht": (_ersetze(k, i[(KOMPONENTE_VERBRAUCHT, "W1", 420)], zustand="box=L2 pno=800"), {"P7"}),
        "Teil fehlt bei Montageende": ([e for n, e in enumerate(k) if n != i[(KOMPONENTE_VERBRAUCHT, "W1", 450)]], {"P7"}),
        "Box-Mengenbilanz überschritten": (einf(k, nach(KOMPONENTE_VERBRAUCHT, "W1", 450),
                                                _e(460, KOMPONENTE_VERBRAUCHT, "W1", "RASS2", "box=L2 pno=813")), {"P7"}),
        # box_entnommen L1 mit verschieben (A06: Platz erst nach dem letzten montage_ende frei), damit der Fall
        # nur den Vorgängerfehler enthält; die Entnahme während der Montage prüft „Box entnommen vor Montageende“
        "Vorgänger nicht abgeschlossen": (_ersetze(_ersetze(k, i[(MONTAGE_ENDE, "W1", 196)], zeit=420),
                                                   i[(BOX_ENTNOMMEN, "L1", 196)], zeit=420), {"P8"}),
        "Ankunft an anderer Station während Montage": (einf(k, nach(KOMPONENTE_VERBRAUCHT, "W1", 80),
                                                            _e(90, WERKSTUECK_ANKUNFT, "W1", "RASS2")), {"P8"}),
        "Station doppelt belegt": (_ersetze(k[:i[(MONTAGE_START, "W1", 60)] + 1], 0, zustand="ziel=RASS1 saetze=W1,W2")
                                   + [_e(60, WERKSTUECK_ANKUNFT, "W2", "RASS1"),
                                      _e(60, MONTAGE_START, "W2", "RASS1", "box=L1")], {"P9"}),
        "Werkstück wartet an Station": (_ersetze(k, i[(MONTAGE_START, "W1", 400)], zeit=401), {"P10"}),
        "Wiederkehr zu früh": (_ersetze(_ersetze(k, i[(WERKSTUECK_ANKUNFT, "W1", 400)], zeit=380),
                                        i[(MONTAGE_START, "W1", 400)], zeit=380), {"P10"}),
        "Falscher Grund für verpasste Bearbeitung": (_ersetze(k, i[(BEARBEITUNG_VERPASST, "W1", 250)],
                                                              zustand="grund=station_belegt"), {"P10"}),
        "Abholung mit anderem Fahrzeug": (_ersetze(k, i[(ANKUNFT_ABHOLORT, "L2", 300)], ressource="R2"), {"P11"}),
        "Lieferung an falsche Station": (_ersetze(k, i[(MATERIAL_AN_STATION, "L2", 340)], zustand="station=RASS3"),
                                         {"P11", "P6"}),   # P6 als Folgefehler: Box fehlt dann an RASS2
        "Entzug eines gebundenen Fahrzeugs": (_ersetze(k, i[(FAHRZEUG_ENTZOGEN, "R1", 530)], zeit=270), {"P12"}),
        "Zuordnung während Entzug": (einf(k, nach(FAHRZEUG_ENTZOGEN, "R1", 530),
                                          _e(540, LIEFERBEREIT, "L3", zustand="ziel=RASS3"),
                                          _e(550, ZUORDNUNG, "L3", "R1")), {"P12"}),
    }
    alles_ok = True
    for name, (log, erwartet) in faelle.items():
        f = pruefe(log)
        regeln = {x.split(":")[0] for x in f}
        erkannt = regeln == erwartet
        alles_ok &= erkannt
        soll = ", ".join(sorted(erwartet)) or "keine"
        print(f"{'OK ' if erkannt else 'FEHLER'}  {name:42s} erwartet {soll:8s} {f or 'keine Verstöße'}")
    print(f"\n{len(faelle)} Fälle. " + ("Selbsttest bestanden." if alles_ok else "Selbsttest NICHT bestanden."))
    return alles_ok


def _umlaufzeiten(werte):
    u = dict(UMLAUFZEIT)
    for w in werte or []:
        st, s = w.split("=", 1)
        u[st] = float(s)
    return u


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--protokoll", default=str(PROJEKT / "ergebnisse" / "ereignisprotokoll_fifo_konkurrenz.csv"))
    p.add_argument("--umlaufzeit", action="append", metavar="STATION=SEKUNDEN",
                   help="Umlaufzeit je Station, z. B. RASS2=195 oder für T2 RASS1=20 "
                        "(Standard: RASS1 bis RASS3 je 150 s, ANNAHME W1)")
    p.add_argument("--selbsttest", action="store_true")
    args = p.parse_args()
    if args.selbsttest:
        return selbsttest()
    with open(args.protokoll, encoding="utf-8-sig") as f:
        log = list(csv.DictReader(f, delimiter=";"))
    fehler, nicht_pruefbar, offen = pruefe_bericht(log, umlaufzeit=_umlaufzeiten(args.umlaufzeit))
    print("\n".join(fehler) if fehler else f"Keine Verstöße in {args.protokoll}")
    if nicht_pruefbar:
        print(f"Nicht prüfbar (keine passenden Ereignisse im Protokoll): {', '.join(nicht_pruefbar)}")
    if p5_modus(log) == "saetze":
        print("Hinweis P5: kein box_entnommen im Protokoll; Platz gilt als frei, sobald alle Sätze der Box "
              "verbraucht sind (ANNAHME, docs/pruefprogramm.md)")
    if offen:
        print("Offen am Laufende:\n  " + "\n  ".join(offen))


if __name__ == "__main__":
    main()
