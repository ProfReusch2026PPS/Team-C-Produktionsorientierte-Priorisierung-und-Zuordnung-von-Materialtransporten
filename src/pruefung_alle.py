"""Prüft alle Ereignisprotokolle in einem Durchgang und schreibt eine Übersicht.

Nutzt nur src/pruefung.py (pruefe_bericht, p5_modus, UMLAUFZEIT), nicht Planer oder Simulation:
Planung, Simulation und Ergebnisprüfung sind getrennt aufrufbar (Aufgabenstellung S. 7).
Die Protokolle werden nur gelesen, nicht verändert oder neu erzeugt.

Dateinamen: ereignisprotokoll_<regel>_<szenario>.csv. Regel = Text bis zum ersten Unterstrich
(die Regelnamen fifo, gesamt, produktion enthalten keinen), Szenario = der Rest, darf also
Unterstriche enthalten (z. B. stressfall_1). Passt ein Name nicht, wird das gemeldet und die Datei
trotzdem geprüft, Regel und Szenario bleiben leer.

Sonderparameter je Protokoll (z. B. Modelltest T2: Umlaufzeit RASS1 = 20 s) stehen in
data/pruefung_sonderparameter.csv (Spalten muster;parameter;wert;begruendung). Ohne Treffer gelten
UMLAUFZEIT und KAPAZITAET aus src/pruefung.py. Erläuterung: docs/pruefprogramm.md, Abschnitt 4.

Aufruf:  python -m src.pruefung_alle [--ordner ergebnisse] [--muster "ereignisprotokoll_*.csv"]
                                     [--sonderparameter data/pruefung_sonderparameter.csv]
                                     [--ausgabe ergebnisse]
Rückgabewert: 0 = alle Protokolle ohne Verstöße; 1 = mindestens ein Protokoll mit Verstößen,
nicht lesbar oder keines gefunden; 2 = Konfigurationsdatei fehlerhaft (dann wird nichts geprüft).
"""
import argparse
import csv
import math
import re
import shlex
import subprocess
import sys
from datetime import datetime
from fnmatch import fnmatchcase
from pathlib import Path

from .pruefung import KAPAZITAET, UMLAUFZEIT, p5_modus, pruefe_bericht
from .db import PROJEKT

STANDARD_ORDNER = PROJEKT / "ergebnisse"
STANDARD_MUSTER = "ereignisprotokoll_*.csv"
STANDARD_SONDERPARAMETER = PROJEKT / "data" / "pruefung_sonderparameter.csv"
NAME = re.compile(r"^ereignisprotokoll_(?P<regel>[A-Za-z0-9-]+)_(?P<szenario>[A-Za-z0-9][A-Za-z0-9._-]*)\.csv$")
PFLICHTSPALTEN = ("zeit", "ereignis", "id")
KONFIG_SPALTEN = ("muster", "parameter", "wert", "begruendung")
SPALTEN = ["datei", "regel", "szenario", "hinweis_name", "status", "ereignisse", "umlaufzeiten",
           "sonderparameter", "p5_modus", "anzahl_verstoesse", "verstoesse", "nicht_pruefbar", "offen"]
TRENNER = " | "        # trennt mehrere Einträge innerhalb einer CSV-Zelle


class KonfigFehler(Exception):
    pass


def lies_name(dateiname):
    """'ereignisprotokoll_fifo_t2.csv' -> ('fifo', 't2', ''); passt der Name nicht: ('', '', Hinweis)."""
    m = NAME.match(dateiname)
    if not m:
        return "", "", "Name passt nicht zu ereignisprotokoll_<regel>_<szenario>.csv"
    return m["regel"], m["szenario"], ""


def lade_sonderparameter(pfad):
    """Liest die Konfigurationsdatei. Fehler im Aufbau brechen ab, statt still zu raten."""
    pfad = Path(pfad)
    if not pfad.exists():
        raise KonfigFehler(f"Konfigurationsdatei {pfad} nicht gefunden")
    with open(pfad, encoding="utf-8-sig", newline="") as f:
        leser = csv.DictReader(f, delimiter=";")
        zeilen = list(leser)
        kopf = [k.strip() for k in (leser.fieldnames or [])]
    if kopf != list(KONFIG_SPALTEN):
        raise KonfigFehler(f"{pfad.name}: Kopfzeile muss {';'.join(KONFIG_SPALTEN)} sein "
                           f"(gefunden: {';'.join(kopf) or 'leer'})")
    eintraege = []
    for nr, z in enumerate(zeilen, start=2):          # Zeile 1 ist die Kopfzeile
        muster = (z.get("muster") or "").strip()
        if not muster or muster.startswith("#"):        # Leer- und Kommentarzeilen überspringen
            continue
        if None in z or any(z.get(s) is None for s in KONFIG_SPALTEN):
            raise KonfigFehler(f"{pfad.name}, Zeile {nr}: erwartet genau 4 Felder "
                               f"({';'.join(KONFIG_SPALTEN)})")
        parameter, wert = z["parameter"].strip(), z["wert"].strip()
        if parameter != "kapazitaet" and not re.fullmatch(r"umlaufzeit_[A-Za-z0-9]+", parameter):
            raise KonfigFehler(f"{pfad.name}, Zeile {nr}: unbekannter Parameter '{parameter}' "
                               "(zulässig: umlaufzeit_<Station>, kapazitaet)")
        try:
            zahl = float(wert.replace(",", "."))
        except ValueError:
            raise KonfigFehler(f"{pfad.name}, Zeile {nr}: Wert '{wert}' ist keine Zahl") from None
        if not math.isfinite(zahl) or zahl <= 0 or (parameter == "kapazitaet" and zahl != int(zahl)):
            raise KonfigFehler(f"{pfad.name}, Zeile {nr}: unzulässiger Wert {wert} für {parameter}")
        if not z["begruendung"].strip():
            raise KonfigFehler(f"{pfad.name}, Zeile {nr}: Begründung fehlt")
        eintraege.append({"zeile": nr, "muster": muster, "parameter": parameter, "wert": zahl,
                          "begruendung": z["begruendung"].strip()})
    return eintraege


def parameter_fuer(dateiname, eintraege):
    """Umlaufzeiten, Kapazität und angewandte Zeilen für ein Protokoll.
    Setzen zwei passende Zeilen denselben Parameter verschieden, wird das gemeldet (kein Vorrang geraten)."""
    gesetzt, quelle, widerspruch = {}, {}, []
    for e in eintraege:
        if not fnmatchcase(dateiname, e["muster"]):
            continue
        p = e["parameter"]
        if p in gesetzt and gesetzt[p] != e["wert"]:
            widerspruch.append(f"{p}: Zeile {quelle[p]} ({gesetzt[p]:g}) und Zeile {e['zeile']} ({e['wert']:g})")
            continue
        gesetzt[p], quelle[p] = e["wert"], e["zeile"]
    umlaufzeit = dict(UMLAUFZEIT)
    for p, w in gesetzt.items():
        if p.startswith("umlaufzeit_"):
            umlaufzeit[p.split("_", 1)[1]] = w
    kapazitaet = int(gesetzt.get("kapazitaet", KAPAZITAET))
    angewandt = [f"{p}={w:g} (Zeile {quelle[p]})" for p, w in gesetzt.items()]
    return umlaufzeit, kapazitaet, angewandt, widerspruch


def lies_protokoll(pfad):
    """Gibt die Ereignisse zurück oder wirft ValueError mit verständlichem Grund."""
    try:
        with open(pfad, encoding="utf-8-sig", newline="") as f:
            leser = csv.DictReader(f, delimiter=";")
            log = list(leser)
            spalten = leser.fieldnames or []
    except UnicodeDecodeError as err:
        raise ValueError(f"keine UTF-8-Datei ({err.reason})") from None
    except OSError as err:
        raise ValueError(f"Datei nicht lesbar ({err.strerror})") from None
    fehlend = [s for s in PFLICHTSPALTEN if s not in spalten]
    if fehlend:
        raise ValueError(f"Spalten fehlen: {', '.join(fehlend)} (gefunden: {';'.join(spalten) or 'keine'})")
    if not log:
        raise ValueError("keine Ereignisse im Protokoll")
    for nr, e in enumerate(log, start=2):
        if None in e:
            raise ValueError(f"Zeile {nr}: mehr Felder als Spalten")
        if any(not (e.get(s) or "").strip() for s in PFLICHTSPALTEN):
            raise ValueError(f"Zeile {nr}: zeit, ereignis oder id leer")
        try:
            zahl = float(e["zeit"])
        except ValueError:
            zahl = math.nan
        if not math.isfinite(zahl):
            raise ValueError(f"Zeile {nr}: Zeit '{e['zeit']}' ist keine endliche Zahl")
    return log


def pruefe_datei(pfad, eintraege):
    regel, szenario, hinweis = lies_name(pfad.name)
    umlaufzeit, kapazitaet, angewandt, widerspruch = parameter_fuer(pfad.name, eintraege)
    z = {"datei": _anzeige(pfad), "regel": regel, "szenario": szenario, "hinweis_name": hinweis,
         "umlaufzeiten": " ".join(f"{st}={s:g}" for st, s in sorted(umlaufzeit.items())),
         "sonderparameter": TRENNER.join(angewandt), "ereignisse": "", "p5_modus": "",
         "anzahl_verstoesse": "", "verstoesse": [], "nicht_pruefbar": [], "offen": []}
    if widerspruch:
        z["status"] = "Sonderparameter widersprüchlich"
        z["verstoesse"] = ["nicht geprüft: " + w for w in widerspruch]
        return z
    try:
        log = lies_protokoll(pfad)
    except ValueError as err:
        z["status"], z["verstoesse"] = "nicht lesbar", [str(err)]
        return z
    z["ereignisse"] = len(log)
    try:
        fehler, nicht_pruefbar, offen = pruefe_bericht(log, umlaufzeit=umlaufzeit, kapazitaet=kapazitaet)
        modus = p5_modus(log)
    except Exception as err:                # Prüfung bricht ab: melden, übrige Protokolle weiter prüfen
        z["status"], z["verstoesse"] = "Prüfung abgebrochen", [f"{type(err).__name__}: {err}"]
        return z
    z.update(status="Verstöße" if fehler else "ok", anzahl_verstoesse=len(fehler), verstoesse=fehler,
             nicht_pruefbar=nicht_pruefbar, offen=offen,
             p5_modus=modus or "– (keine Lieferung an eine Station)")
    return z


def _anzeige(pfad):
    pfad = Path(pfad).resolve()
    try:
        return pfad.relative_to(PROJEKT).as_posix()
    except ValueError:
        return str(pfad)


def _git(*args):
    try:
        r = subprocess.run(["git", *args], cwd=PROJEKT, capture_output=True, text=True, timeout=10)
        return r.stdout.rstrip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def stand(ausgaben):
    """Commit-Hash; Zusatz, wenn es außer den Ausgabedateien lokale Änderungen gibt."""
    commit = (_git("rev-parse", "HEAD") or "").strip()
    if not commit:
        return "unbekannt (kein Git-Repository gefunden)"
    ausnahmen = {_anzeige(p) for p in ausgaben}
    geaendert = [z[3:].strip('"') for z in (_git("status", "--porcelain", "--untracked-files=all") or "").splitlines()
                 if z[3:].strip('"') not in ausnahmen]
    if geaendert:
        return f"{commit} + lokale Änderungen ({', '.join(geaendert[:5])}{', …' if len(geaendert) > 5 else ''})"
    return commit


def _kurz(nicht_pruefbar):
    """'P5 (bedingt: …)' -> 'P5 bedingt', 'P10 Wiederkehr an RASS1 (…)' -> 'P10 Wiederkehr an RASS1'."""
    out = []
    for x in nicht_pruefbar:
        kopf = x.split(" (")[0]
        out.append(kopf + (" bedingt" if "(bedingt" in x else ""))
    return ", ".join(out) or "–"


def _md(text):
    return str(text).replace("|", "\\|")


def schreibe_csv(pfad, zeilen):
    with open(pfad, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SPALTEN, delimiter=";", lineterminator="\n")
        w.writeheader()
        for z in zeilen:
            w.writerow({k: TRENNER.join(map(str, z[k])) if isinstance(z[k], list) else z[k] for k in SPALTEN})


def schreibe_md(pfad, zeilen, kopf):
    t = ["# Prüfbericht aller Ereignisprotokolle", "",
         "Erzeugt mit dem unabhängigen Prüfprogramm (`src/pruefung.py`, Regeln P1–P12: "
         "`docs/pruefprogramm.md`). Nicht von Hand bearbeiten, sondern neu erzeugen.", ""]
    t += [f"- **{k}:** {v}" for k, v in kopf.items()]
    t += ["", "| Datei | Regel | Szenario | Ereignisse | Umlaufzeit (s) | P5-Modus | Status | Verstöße | "
          "Nicht prüfbar | Offen am Laufende |", "|---|---|---|---:|---|---|---|---:|---|---:|"]
    for z in zeilen:
        t.append("| " + " | ".join(_md(x) for x in (
            Path(z["datei"]).name, z["regel"] or "–", z["szenario"] or "–", z["ereignisse"] or "–",
            z["umlaufzeiten"] + (" ⚑" if z["sonderparameter"] else ""), z["p5_modus"] or "–", z["status"],
            z["anzahl_verstoesse"] if z["anzahl_verstoesse"] != "" else "–", _kurz(z["nicht_pruefbar"]),
            len(z["offen"]))) + " |")
    t += ["", "⚑ = Sonderparameter aus der Konfigurationsdatei. P5-Modus: siehe `docs/pruefprogramm.md`, "
          "Abschnitt 5 (Annahme zu P5).", ""]
    details = [z for z in zeilen if z["verstoesse"] or z["hinweis_name"] or z["sonderparameter"] or z["offen"]]
    if details:
        t += ["## Einzelheiten", ""]
    for z in details:
        t += [f"### {_md(Path(z['datei']).name)}", ""]
        if z["hinweis_name"]:
            t.append(f"- Hinweis: {_md(z['hinweis_name'])}")
        if z["sonderparameter"]:
            t.append(f"- Sonderparameter: {_md(z['sonderparameter'])}")
        t += [f"- {'Verstoß' if z['status'] == 'Verstöße' else z['status']}: {_md(v)}" for v in z["verstoesse"]]
        t += [f"- Offen am Laufende: {_md(o)}" for o in z["offen"]]
        t.append("")
    Path(pfad).write_text("\n".join(t), encoding="utf-8", newline="\n")


def main(argv=None):
    p = argparse.ArgumentParser(description="Prüft alle Ereignisprotokolle mit src/pruefung.py und schreibt "
                                            "pruefbericht_alle.csv und pruefbericht_alle.md.")
    p.add_argument("--ordner", default=str(STANDARD_ORDNER), help="Ordner mit den Protokollen (Standard: ergebnisse)")
    p.add_argument("--muster", default=STANDARD_MUSTER, help=f"Dateimuster (Standard: {STANDARD_MUSTER})")
    p.add_argument("--sonderparameter", default=str(STANDARD_SONDERPARAMETER),
                   help="Konfigurationsdatei (Standard: data/pruefung_sonderparameter.csv)")
    p.add_argument("--ausgabe", help="Ordner für die Berichte (Standard: wie --ordner)")
    args = p.parse_args(argv)
    ordner = Path(args.ordner)
    ausgabe = Path(args.ausgabe) if args.ausgabe else ordner
    try:
        eintraege = lade_sonderparameter(args.sonderparameter)
    except KonfigFehler as err:
        print(f"Konfigurationsfehler: {err}. Nichts geprüft.")
        return 2

    ausgaben = [ausgabe / "pruefbericht_alle.csv", ausgabe / "pruefbericht_alle.md"]
    eigene = {a.resolve() for a in ausgaben}           # eigene Berichte nie als Protokoll lesen
    dateien = sorted(d for d in ordner.glob(args.muster) if d.is_file() and d.resolve() not in eigene)
    zeilen = [pruefe_datei(d, eintraege) for d in dateien]
    kopf = {
        "Datum": datetime.now().astimezone().strftime("%d.%m.%Y %H:%M:%S %Z").strip(),
        "Commit": stand(ausgaben),
        "Aufruf": "`" + shlex.join(["python", "-m", "src.pruefung_alle",
                                    *(argv if argv is not None else sys.argv[1:])]) + "`",
        "Protokolle": f"{len(zeilen)} Dateien `{args.muster}` in `{_anzeige(ordner)}`",
        "Standard-Umlaufzeit": " ".join(f"{st}={s:g} s" for st, s in UMLAUFZEIT.items())
                               + " (`UMLAUFZEIT` in `src/pruefung.py`, ⚠ ANNAHME W1)",
        "Sonderparameter": f"`{_anzeige(args.sonderparameter)}` (Einträge: {len(eintraege)})",
        "Python": sys.version.split()[0],
    }
    ausgabe.mkdir(parents=True, exist_ok=True)
    schreibe_csv(ausgaben[0], zeilen)
    schreibe_md(ausgaben[1], zeilen, kopf)

    for z in zeilen:
        extra = f" ({z['hinweis_name']})" if z["hinweis_name"] else ""
        print(f"{z['status']:12s} {Path(z['datei']).name}{extra}"
              + (f": {z['anzahl_verstoesse']} Verstöße" if z["status"] == "Verstöße" else "")
              + (f": {z['verstoesse'][0]}" if z["status"] not in ("ok", "Verstöße") else ""))
    schlecht = [z for z in zeilen if z["status"] != "ok"]
    if not zeilen:
        print(f"Keine Protokolle '{args.muster}' in {ordner} gefunden"
              + ("" if ordner.is_dir() else " (Ordner existiert nicht)") + ".")
    print(f"\n{len(zeilen)} Protokolle geprüft, {len(schlecht)} mit Verstößen oder nicht prüfbar. "
          f"Bericht: {_anzeige(ausgaben[0])}, {_anzeige(ausgaben[1])}")
    return 1 if schlecht or not zeilen else 0


if __name__ == "__main__":
    sys.exit(main())
