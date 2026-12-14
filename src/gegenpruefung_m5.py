"""Unabhängige Gegenprüfung der 27 M5-Versuchsläufe (Arbeitspaket A).

Liest nur die Ereignisprotokolle, die Eingabedaten in data/testdaten/ und die Fahrzeitstufen in
data/testdaten/sensitivitaet/szenarien.csv. Nutzt weder Planer noch Simulation und auch nicht
src/pruefung.py, damit die Gegenprüfung eine zweite, getrennte Rechnung ist.

Je Lauf (Zeile in ergebnisse/fahrzeitvergleich.csv) wird geprüft:
  - Lieferungen: alle Lieferungen aus lieferungen.csv genau einmal zugeordnet und genau einmal an
    die Zielstation übergeben; Satzangabe im Protokoll wie in lieferungen.csv.
  - Montagen: alle Werkstück-Stations-Paare aus werkstueckbedarf.csv genau einmal begonnen und
    genau einmal beendet; Dauer = montage_dauer aus werkstueckbedarf.csv.
  - Mengenbilanz je Box: Zugang aus den reservierten Sätzen (Anzahl Sätze × Bedarf je Werkstück)
    = Verbrauch + Rest; erwartet ist Rest 0, weil jeder Satz genau einmal montiert wird.
  - Fahrzeiten: Lastfahrt (beladen -> ankunft_ziel) und Leerfahrt (zuordnung -> ankunft_abholort)
    gleich der Fahrzeit der Stufe (szenarien.csv, AP-fahrzeit-<stufe>); Wartezeit am vollen
    Übergabeplatz (ankunft_ziel -> material_an_station) wird getrennt ausgewiesen.
  - Wiederkehr: nach jeder weiterfahrt eine werkstueck_ankunft an derselben Station nach UMLAUF s.
  - Fahrzeugentzug (nur Stressfall 2): Anforderung, Beginn, Ende und Dauer; Fahrzeug bei Beginn
    frei; keine Zuordnung an das Fahrzeug während des Entzugs.
  - Kennzahlen: letztes Montageende und verpasste Bearbeitungen je Grund, abgeglichen mit
    ergebnisse/fahrzeitvergleich.csv.

Ausgabe: ergebnisse/gegenpruefung_m5.csv (Semikolon, UTF-8 mit BOM, eine Zeile je Lauf).
Erläuterung und Befunde: docs/gegenpruefung-m5.md.

Aufruf:  python -m src.gegenpruefung_m5               27 Läufe prüfen, CSV schreiben
         python -m src.gegenpruefung_m5 --selbsttest   eingebaute Fehler in einer Kopie von
                                                       Stressfall 2 (FIFO, Basis) müssen erkannt werden
Rückgabewert: 0 = alle Läufe ohne Abweichung bzw. Selbsttest bestanden, 1 = sonst.
"""
import csv
import sys
from collections import Counter, defaultdict

from .db import PROJEKT

ERG = PROJEKT / "ergebnisse"
DATEN = PROJEKT / "data" / "testdaten"
VERGLEICH = ERG / "fahrzeitvergleich.csv"
SZENARIEN = DATEN / "sensitivitaet" / "szenarien.csv"
AUSGABE = ERG / "gegenpruefung_m5.csv"

# Komponenten je Werkstück und Station: docs/pruefprogramm.md, Abschnitt 2 (BEDARF);
# Referenzpaket Team C, Abschnitt 2 (Tabelle „Bedarf je Werkstück“).
BEDARF = {"RASS1": {"800": 1, "814": 1}, "RASS2": {"813": 1, "811": 1}, "RASS3": {"831": 1}}
# ANNAHME W1 / Referenzpaket A08: nächster Besuch derselben Station nach 150 s.
UMLAUF = 150
TRENNER = " | "
SPALTEN = [
    "szenario", "regel", "fahrzeitstufe", "protokoll", "status",
    "lieferungen_soll", "lieferungen_genau_einmal", "montagen_soll", "montagen_genau_einmal",
    "montagedauer_abweichend", "mengenbilanz_boxen_ok", "restmaterial",
    "fahrzeiten_soll", "fahrten_abweichend", "wartezeit_uebergabeplatz_s", "wiederkehr_abweichend",
    "letztes_montageende_s", "verpasst_material", "verpasst_station_belegt", "verpasst_vorgaenger",
    "entzug_fahrzeug", "entzug_anforderung_s", "entzug_beginn_s", "entzug_ende_s", "entzug_dauer_s",
    "entzug_frei_bei_beginn", "zuordnung_waehrend_entzug",
    "abgleich_fahrzeitvergleich", "abweichungen",
]


def lies(pfad):
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def zustand(e):
    return dict(t.split("=", 1) for t in (e.get("zustand") or "").split() if "=" in t)


def fahrzeiten_je_stufe():
    """{'niedrig': {'RASS1': 96, ...}, 'basis': {...}, 'hoch': {...}} aus den AP-Szenarien."""
    stufen = defaultdict(dict)
    for z in lies(SZENARIEN):
        if z["szenario"].startswith("AP-fahrzeit-") and z["parameter"].startswith("fahrzeit_PICKSORT_"):
            stufen[z["szenario"].removeprefix("AP-fahrzeit-")][z["parameter"].removeprefix("fahrzeit_PICKSORT_")] = float(z["wert"])
    return stufen


def fahrzeit(fz, von, nach):
    """Fahrzeit zwischen zwei Orten; nur Strecken über PICKSORT sind festgelegt (Referenzpaket A03)."""
    if von == nach:
        return 0.0
    if von == "PICKSORT":
        return fz[nach]
    if nach == "PICKSORT":
        return fz[von]
    return None


def pruefe_lauf(zeile, fz, log=None):
    """Prüft einen Lauf. log: Ereignisliste (nur für den Selbsttest), sonst wird das Protokoll gelesen."""
    sz, regel, stufe = zeile["szenario"], zeile["regel"], zeile["fahrzeitstufe"]
    log = lies(ERG / zeile["protokoll"]) if log is None else [dict(e) for e in log]
    log.sort(key=lambda e: float(e["zeit"]))          # stabil: Protokollreihenfolge bei gleicher Zeit
    lieferungen = {z["id"]: z for z in lies(DATEN / sz / "lieferungen.csv")}
    bedarf = {(z["werkstueck"], z["station"]): float(z["montage_dauer"])
              for z in lies(DATEN / sz / "werkstueckbedarf.csv")}
    entzug_soll = lies(DATEN / sz / "fahrzeugentzug.csv") if (DATEN / sz / "fahrzeugentzug.csv").exists() else []
    abw = []
    r = {"szenario": sz, "regel": regel, "fahrzeitstufe": stufe, "protokoll": zeile["protokoll"],
         "fahrzeiten_soll": " ".join(f"{k}={v:g}" for k, v in sorted(fz.items()))}

    ev = defaultdict(list)                     # (ereignis, id) -> [Ereignisse]
    for e in log:
        ev[(e["ereignis"], e["id"])].append(e)
    t = lambda e: float(e["zeit"])

    # --- Lieferungen ---
    ok_l = 0
    for lid, l in lieferungen.items():
        zu, ma, lb = ev[("zuordnung", lid)], ev[("material_an_station", lid)], ev[("lieferbereit", lid)]
        fehler = []
        if len(zu) != 1:
            fehler.append(f"{len(zu)}× zugeordnet")
        if len(ma) != 1:
            fehler.append(f"{len(ma)}× übergeben")
        elif zustand(ma[0]).get("station") != l["ziel"]:
            fehler.append(f"an {zustand(ma[0]).get('station')} statt {l['ziel']} übergeben")
        if len(lb) != 1 or zustand(lb[0]).get("saetze") != l["saetze"] or t(lb[0]) != float(l["bereit"]):
            fehler.append("lieferbereit weicht von lieferungen.csv ab (Zeit oder Sätze)")
        if fehler:
            abw.append(f"Lieferung {lid}: " + ", ".join(fehler))
        else:
            ok_l += 1
    fremde = {e["id"] for e in log if e["ereignis"] == "lieferbereit"} - set(lieferungen)
    if fremde:
        abw.append(f"Lieferungen nicht in lieferungen.csv: {sorted(fremde)}")
    r["lieferungen_soll"] = len(lieferungen)
    r["lieferungen_genau_einmal"] = ok_l

    # --- Montagen ---
    start = defaultdict(list)
    ende = defaultdict(list)
    for e in log:
        if e["ereignis"] == "montage_start":
            start[(e["id"], e["ressource"])].append(e)
        elif e["ereignis"] == "montage_ende":
            ende[(e["id"], e["ressource"])].append(t(e))
    ok_m, dauer_abw = 0, []
    for k, soll in bedarf.items():
        if len(start[k]) == 1 and len(ende[k]) == 1:
            ok_m += 1
            ist = ende[k][0] - t(start[k][0])
            if abs(ist - soll) > 1e-9:
                dauer_abw.append(f"{k[0]}@{k[1]}: {ist:g} s statt {soll:g} s")
        else:
            abw.append(f"Montage {k[0]} an {k[1]}: {len(start[k])}× begonnen, {len(ende[k])}× beendet")
    fremde = (set(start) | set(ende)) - set(bedarf)
    if fremde:
        abw.append(f"Montagen nicht in werkstueckbedarf.csv: {sorted(fremde)}")
    r["montagen_soll"] = len(bedarf)
    r["montagen_genau_einmal"] = ok_m
    r["montagedauer_abweichend"] = TRENNER.join(dauer_abw)
    abw += [f"Montagedauer {x}" for x in dauer_abw]

    # --- Mengenbilanz je Box ---
    verbrauch = defaultdict(Counter)
    for e in log:
        if e["ereignis"] == "komponente_verbraucht":
            z = zustand(e)
            verbrauch[z.get("box")][z.get("pno")] += 1
    bilanz_ok, rest_txt = 0, []
    for lid, l in lieferungen.items():
        saetze = [s for s in l["saetze"].split(",") if s]
        zugang = Counter({p: n * len(saetze) for p, n in BEDARF[l["ziel"]].items()})
        v = verbrauch.get(lid, Counter())
        rest = Counter(zugang)
        rest.subtract(v)
        negativ = {p: n for p, n in rest.items() if n < 0}
        offen = {p: n for p, n in rest.items() if n > 0}
        if negativ:
            abw.append(f"Box {lid}: Verbrauch über Zugang {dict(negativ)}")
        elif offen:
            rest_txt.append(f"{lid}: {dict(offen)}")
            abw.append(f"Box {lid}: Restmaterial {dict(offen)} (alle Sätze sollten verbraucht sein)")
        else:
            bilanz_ok += 1
    fremde = set(verbrauch) - set(lieferungen)
    if fremde:
        abw.append(f"Verbrauch aus unbekannten Boxen: {sorted(fremde)}")
    r["mengenbilanz_boxen_ok"] = f"{bilanz_ok}/{len(lieferungen)}"
    r["restmaterial"] = TRENNER.join(rest_txt)

    # --- Fahrzeiten und Wartezeit am Übergabeplatz ---
    pos = {}
    for z in lies(DATEN / sz / "fahrzeuge.csv"):
        pos[z["id"]] = z["start"]
    fahrt_abw, warten = [], 0.0
    # Positionen in zeitlicher Reihenfolge nachführen (Leerfahrt hängt von der letzten Position ab)
    for e in log:
        if e["ereignis"] == "zuordnung":
            lid, fzg = e["id"], e["ressource"]
            ab = ev[("ankunft_abholort", lid)]
            if not ab:
                fahrt_abw.append(f"Leerfahrt {lid}/{fzg}: kein ankunft_abholort")
            else:
                soll = fahrzeit(fz, pos.get(fzg), lieferungen[lid]["abholort"])
                ist = t(ab[0]) - t(e)
                if soll is None or abs(ist - soll) > 1e-9:
                    fahrt_abw.append(f"Leerfahrt {lid}/{fzg} {pos.get(fzg)}->{lieferungen[lid]['abholort']}: {ist:g} s, Soll {soll}")
        elif e["ereignis"] == "beladen":
            lid = e["id"]
            az = ev[("ankunft_ziel", lid)]
            if not az:
                fahrt_abw.append(f"Lastfahrt {lid}: kein ankunft_ziel")
            else:
                soll = fahrzeit(fz, lieferungen[lid]["abholort"], lieferungen[lid]["ziel"])
                ist = t(az[0]) - t(e)
                if soll is None or abs(ist - soll) > 1e-9:
                    fahrt_abw.append(f"Lastfahrt {lid}: {ist:g} s, Soll {soll}")
        elif e["ereignis"] == "material_an_station":
            az = ev[("ankunft_ziel", e["id"])]
            if az:
                warten += t(e) - t(az[0])
        elif e["ereignis"] == "fahrzeug_frei":
            p = zustand(e).get("pos")
            if p:
                pos[e["id"]] = p
        elif e["ereignis"] == "fahrzeug_zurueck":
            p = zustand(e).get("pos")
            if p:
                pos[e["id"]] = p
    r["fahrten_abweichend"] = TRENNER.join(fahrt_abw)
    r["wartezeit_uebergabeplatz_s"] = f"{warten:g}"
    abw += fahrt_abw

    # --- Wiederkehr nach Weiterfahrt ---
    ankuenfte = defaultdict(list)
    for e in log:
        if e["ereignis"] == "werkstueck_ankunft":
            ankuenfte[(e["id"], e["ressource"])].append(t(e))
    wk_abw = []
    for e in log:
        if e["ereignis"] == "weiterfahrt":
            k, soll = (e["id"], e["ressource"]), t(e) + UMLAUF
            if soll not in ankuenfte[k]:
                wk_abw.append(f"{k[0]}@{k[1]} weiter bei {t(e):g}, keine Ankunft bei {soll:g}")
    r["wiederkehr_abweichend"] = TRENNER.join(wk_abw)
    abw += [f"Wiederkehr {x}" for x in wk_abw]

    # --- Kennzahlen ---
    enden = [t(e) for e in log if e["ereignis"] == "montage_ende"]
    r["letztes_montageende_s"] = f"{max(enden):g}" if enden else ""
    gruende = Counter(zustand(e).get("grund") for e in log if e["ereignis"] == "bearbeitung_verpasst")
    for g in ("material", "station_belegt", "vorgaenger"):
        r[f"verpasst_{g}"] = gruende.get(g, 0)
    unbekannt = set(gruende) - {"material", "station_belegt", "vorgaenger"}
    if unbekannt:
        abw.append(f"unbekannte Gründe für verpasste Bearbeitung: {sorted(map(str, unbekannt))}")

    # --- Fahrzeugentzug ---
    if entzug_soll:
        s = entzug_soll[0]
        fzg, anf_soll, dauer_soll = s["fahrzeug"], float(s["anforderung_s"]), float(s["dauer_s"])
        anf, beg, end = ev[("entzug_angefordert", fzg)], ev[("fahrzeug_entzogen", fzg)], ev[("fahrzeug_zurueck", fzg)]
        r["entzug_fahrzeug"] = fzg
        if len(anf) == len(beg) == len(end) == 1:
            ta, tb, te = t(anf[0]), t(beg[0]), t(end[0])
            r.update({"entzug_anforderung_s": f"{ta:g}", "entzug_beginn_s": f"{tb:g}",
                      "entzug_ende_s": f"{te:g}", "entzug_dauer_s": f"{te - tb:g}"})
            if ta != anf_soll:
                abw.append(f"Entzug angefordert bei {ta:g} s statt {anf_soll:g} s")
            if te - tb != dauer_soll:
                abw.append(f"Entzug dauert {te - tb:g} s statt {dauer_soll:g} s")
            # Fahrzeug frei bei Beginn: letzte Zuordnung vor Beginn ist mit fahrzeug_frei abgeschlossen
            gebunden = None
            for e in log:
                if t(e) > tb or e is beg[0]:
                    break
                if e["ereignis"] == "zuordnung" and e["ressource"] == fzg:
                    gebunden = e["id"]
                elif e["ereignis"] == "fahrzeug_frei" and e["id"] == fzg:
                    gebunden = None
            r["entzug_frei_bei_beginn"] = "ja" if gebunden is None else f"nein (gebunden an {gebunden})"
            if gebunden is not None:
                abw.append(f"Entzug von {fzg} bei {tb:g} s, obwohl an {gebunden} gebunden")
            # Beginn = Anforderung, falls frei, sonst erste Freigabe nach der Anforderung (Referenzpaket A12)
            freigaben = [t(e) for e in log if e["ereignis"] == "fahrzeug_frei" and e["id"] == fzg and t(e) >= ta]
            frei_bei_anf = True
            for e in log:
                if t(e) > ta:
                    break
                if e["ereignis"] == "zuordnung" and e["ressource"] == fzg:
                    frei_bei_anf = False
                elif e["ereignis"] == "fahrzeug_frei" and e["id"] == fzg:
                    frei_bei_anf = True
            beg_soll = ta if frei_bei_anf else (freigaben[0] if freigaben else None)
            if beg_soll != tb:
                abw.append(f"Entzug beginnt bei {tb:g} s, erwartet {beg_soll} s (erste Freigabe nach Anforderung)")
            waehrend = [f"{e['id']} bei {t(e):g}" for e in log if e["ereignis"] == "zuordnung"
                        and e["ressource"] == fzg and tb <= t(e) < te]
            r["zuordnung_waehrend_entzug"] = TRENNER.join(waehrend) or "keine"
            if waehrend:
                abw.append(f"Zuordnung an {fzg} während des Entzugs: {waehrend}")
        else:
            abw.append(f"Entzugsereignisse unvollständig: angefordert {len(anf)}×, entzogen {len(beg)}×, zurück {len(end)}×")

    # --- Abgleich mit fahrzeitvergleich.csv ---
    vergleich = []
    if r["letztes_montageende_s"] != zeile["letztes_montageende_s"]:
        vergleich.append(f"letztes Montageende {r['letztes_montageende_s']} statt {zeile['letztes_montageende_s']}")
    if str(ok_m) != zeile["montagen"]:
        vergleich.append(f"Montagen {ok_m} statt {zeile['montagen']}")
    for g in ("material", "station_belegt", "vorgaenger"):
        if str(r[f"verpasst_{g}"]) != zeile[f"verpasst_{g}"]:
            vergleich.append(f"verpasst_{g} {r[f'verpasst_{g}']} statt {zeile[f'verpasst_{g}']}")
    r["abgleich_fahrzeitvergleich"] = TRENNER.join(vergleich) or "übereinstimmend"
    abw += [f"fahrzeitvergleich.csv: {x}" for x in vergleich]

    r["status"] = "ok" if not abw else "Abweichung"
    r["abweichungen"] = TRENNER.join(abw)
    return r


def selbsttest():
    """Baut Fehler in eine Kopie von Stressfall 2 (FIFO, Basis) ein; jeder muss als Abweichung erscheinen.

    Die Fehler werden nur im Speicher eingebaut, die Protokolldatei bleibt unverändert."""
    zeile = next(z for z in lies(VERGLEICH) if z["protokoll"] == "ereignisprotokoll_fifo_stressfall_2.csv")
    fz = fahrzeiten_je_stufe()[zeile["fahrzeitstufe"]]
    basis = lies(ERG / zeile["protokoll"])

    def ohne(ereignis, id_=None, ressource=None):
        """Protokoll ohne das erste passende Ereignis."""
        for n, e in enumerate(basis):
            if e["ereignis"] == ereignis and (id_ is None or e["id"] == id_) and (ressource is None or e["ressource"] == ressource):
                return basis[:n] + basis[n + 1:]
        raise ValueError(f"{ereignis} {id_} nicht im Protokoll")

    def geaendert(ereignis, id_, **neu):
        log = [dict(e) for e in basis]
        e = next(e for e in log if e["ereignis"] == ereignis and e["id"] == id_)
        e.update({k: (f"{v:g}" if isinstance(v, float) else v) for k, v in neu.items()})
        return log

    t = lambda ereignis, id_: float(next(e for e in basis if e["ereignis"] == ereignis and e["id"] == id_)["zeit"])
    doppelt = next(e for e in basis if e["ereignis"] == "material_an_station")
    faelle = {
        "unverändert": (basis, None),
        "Montageende fehlt": (ohne("montage_ende", "P1.1", "RASS2"), "Montage P1.1 an RASS2: 1× begonnen, 0× beendet"),
        "Komponente fehlt": (ohne("komponente_verbraucht", "P1.1"), "Restmaterial"),
        "Zuordnung an R24 während des Entzugs": (basis + [{"zeit": "500", "ereignis": "zuordnung", "id": "L5",
                                                          "ressource": "R24", "zustand": ""}],
                                                 "Zuordnung an R24 während des Entzugs"),
        "Lastfahrt 3 s zu lang": (geaendert("ankunft_ziel", "L2", zeit=t("ankunft_ziel", "L2") + 3), "Lastfahrt L2"),
        "Abholung fehlt": (ohne("ankunft_abholort", "L2"), "kein ankunft_abholort"),
        "doppelte Übergabe": (basis + [dict(doppelt)], "2× übergeben"),
        "Entzug zu kurz": (geaendert("fahrzeug_zurueck", "R24", zeit=t("fahrzeug_zurueck", "R24") - 60),
                           "Entzug dauert 480 s statt 540 s"),
        # P2.1 verpasst RASS3 bei 1.207 s (Material L6 erst bei 1.209 s) und kehrt bei 1.357 s zurück
        "Wiederkehr fehlt": ([e for e in basis if not (e["ereignis"] == "werkstueck_ankunft" and e["id"] == "P2.1"
                                                       and e["ressource"] == "RASS3" and float(e["zeit"]) == 1357)],
                             "keine Ankunft bei 1357"),
    }
    ok = True
    for name, (log, erwartet) in faelle.items():
        r = pruefe_lauf(zeile, fz, log)
        if erwartet is None:
            bestanden = r["status"] == "ok"
        else:
            bestanden = r["status"] != "ok" and erwartet in r["abweichungen"]
        ok &= bestanden
        print(f"{'OK  ' if bestanden else 'FEHL'} {name:38s} erwartet {erwartet or 'keine Abweichung'!s:45.45s} "
              f"gemeldet: {r['abweichungen'][:110] or 'keine'}")
    print(f"\n{len(faelle)} Fälle. " + ("Selbsttest bestanden." if ok else "Selbsttest NICHT bestanden."))
    return 0 if ok else 1


def main():
    if "--selbsttest" in sys.argv[1:]:
        return selbsttest()
    stufen = fahrzeiten_je_stufe()
    laeufe = lies(VERGLEICH)
    ergebnisse = [pruefe_lauf(z, stufen[z["fahrzeitstufe"]]) for z in laeufe]
    with open(AUSGABE, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SPALTEN, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(ergebnisse)
    n_abw = sum(r["status"] != "ok" for r in ergebnisse)
    for r in ergebnisse:
        print(f"{r['status']:10s} {r['protokoll']:52s} Ende {r['letztes_montageende_s']:>5s} s  "
              f"Lieferungen {r['lieferungen_genau_einmal']}/{r['lieferungen_soll']}  "
              f"Montagen {r['montagen_genau_einmal']}/{r['montagen_soll']}  Boxen {r['mengenbilanz_boxen_ok']}"
              + (f"  Entzug {r['entzug_beginn_s']}–{r['entzug_ende_s']} s" if r.get("entzug_beginn_s") else ""))
        if r["abweichungen"]:
            print("           " + r["abweichungen"])
    print(f"\n{len(ergebnisse)} Läufe geprüft, {n_abw} mit Abweichung. Ergebnis: {AUSGABE.relative_to(PROJEKT)}")
    return 1 if n_abw else 0


if __name__ == "__main__":
    sys.exit(main())
