# Code und Projektstruktur – Team C

Prüfungsprojekt IoT Factory, PPS. Offline-Bearbeitung: Das Projekt liest nur
exportierte MES-Daten und verändert nichts an der Anlage.

## Ordnerstruktur

```
team-c-iot-factory/
├── data/
│   ├── raw/          Rohdaten-Export aus MES4 (unverändert, je Export ein Datumsordner)
│   ├── processed/    bereinigte / abgeleitete Daten (reproduzierbar aus raw erzeugt)
│   └── testdaten/    gemeinsame Testdatensätze (konkurrenz_2rass, testlauf_2026-11-09)
├── docs/             Erläuterungen, u. a. parameter-und-testdaten.md, datenwoerterbuch.md
├── ergebnisse/       Befundregister, Parametertabelle, Ereignisprotokolle, Auswertungen
├── src/
│   ├── db.py             Datenbankverbindung (Zugangsdaten aus .env)
│   ├── export_mes4.py    Export aller MES4-Tabellen nach data/raw/<Datum>/
│   ├── dump_zu_sqlite.py MES-Dumps (.sql) ohne DB-Server nach SQLite/CSV umwandeln
│   ├── datenqualitaet.py automatische Grundprüfungen -> Befundregister
│   ├── datenqualitaet_snapshots.py  fachliche Prüfungen der Snapshots -> Befundregister, Proxy, A10
│   ├── parameter.py      Parametertabelle mit Herkunft aus dem letzten Snapshot
│   ├── testdatensatz.py  Testdatensätze erzeugen und laden (lade_testdatensatz)
│   ├── sensitivitaet.py  Szenarien der Sensitivitätsanalyse laden (fahrzeit_fn)
│   ├── planer.py         Zuordnungsregeln (Regel 1, Regel 2, eigene Regel)
│   ├── simulation.py     SimPy-Simulation mit Ereignisprotokoll
│   ├── pruefung.py       unabhängige Prüfung des Ereignisprotokolls
│   ├── pruefung_alle.py  alle Ereignisprotokolle prüfen -> ergebnisse/pruefbericht_alle.csv/.md
│   └── gegenpruefung_m5.py  Gegenprüfung der 27 M5-Läufe -> ergebnisse/gegenpruefung_m5.csv
├── .env.example      Vorlage für Zugangsdaten
└── requirements.txt
```

Planung, Simulation und Prüfung sind getrennt aufrufbar (Vorgabe der Aufgabenstellung).

## Einrichtung (einmalig)

Im VS-Code-Terminal im Projektordner:

```
python -m venv .venv
.venv\Scripts\activate          (Windows)
source .venv/bin/activate       (Mac/Linux)
pip install -r requirements.txt
```

Dann `.env.example` kopieren, in `.env` umbenennen und die Zugangsdaten eintragen.
Die `.env` wird nicht mit Git hochgeladen.

## Aufrufe

Alle Befehle aus dem Projektordner, mit aktivierter `.venv`:

```
python -m src.export_mes4 --limit 100    # Verbindungstest (VPN nötig)
python -m src.export_mes4                # kompletter Export
python -m src.dump_zu_sqlite <Ordner mit .sql-Dumps> --csv   # Snapshots umwandeln
python -m src.datenqualitaet             # Befundregister zum neuesten Export
python -m src.parameter <Snapshot .sql>  # Parametertabelle neu erzeugen (zuerst)
python -m src.testdatensatz [<Snapshot .sql>]  # Testdatensätze neu erzeugen (danach)
python -m src.sensitivitaet               # Übersicht der Sensitivitätsszenarien
python -m src.simulation --regel fifo    # Demo-Simulation (fifo | gesamt | produktion)
python -m src.pruefung                   # prüft das FIFO-Protokoll des Konkurrenzfalls (Regeln: docs/pruefprogramm.md)
python -m src.pruefung --selbsttest      # zeigt, dass die Prüfung Fehler erkennt
python -m src.pruefung_alle              # prüft alle ergebnisse/ereignisprotokoll_*.csv -> ergebnisse/pruefbericht_alle.csv/.md
```

## Stand

- [x] Projektgerüst, Export, Grundprüfungen Datenqualität
- [x] Referenzregeln 1 und 2 (Regel 2 per Enumeration für kleine Fälle)
- [x] Simulationsgerüst Transporte + Ereignisprotokoll, Prüfgerüst
- [x] Testdatensätze und Parametertabelle aus den MES-Daten (siehe docs/parameter-und-testdaten.md)
- [ ] Demo-Daten in simulation.py durch Testdatensatz / Referenzpaket ersetzen
- [ ] Werkstückankünfte, Montage, Weiterfahrt bei Materialmangel modellieren
- [ ] Eigene produktionsorientierte Regel
- [ ] Basisfall, zwei Stressfälle, Sensitivitätsanalyse

Testdaten in Python laden (ohne Rohdaten, direkt aus dem Repo):

```python
from src.testdatensatz import lade_testdatensatz, KONKURRENZ
fahrzeuge, fahrzeit, lieferungen, bedarf = lade_testdatensatz(KONKURRENZ)
```

## Hinweis zu Rohdaten

Die MES-Datenbankabzüge (`.sql`) und daraus erzeugte SQLite-Dateien werden nicht hochgeladen,
weil sie Passwörter enthalten (Tabelle `tblusercontrol`). Jede Person legt sie lokal unter `data/raw/` ab.

## Reihenfolge für Arbeitspaket A (Daten und Prüfung)

Die Snapshots vom 09.11.2026 liegen nur lokal (enthalten Passwörter), z. B. unter
`data/raw/snapshots_2026-11-09/`. Alles Folgende aus dem Projektordner:

```
# 1. optional: Snapshots einmal nach SQLite umwandeln (schneller; mit --csv auch als CSV)
python -m src.dump_zu_sqlite data/raw/snapshots_2026-11-09 --csv
# 2. Datenqualität: Befundregister, Lieferzeit-Proxy, Übergangszeiten (A10), Verknüpfung
python -m src.datenqualitaet_snapshots data/raw/snapshots_2026-11-09 --schreiben
# 3. Parametertabelle (liest den Proxy aus Schritt 2)
python -m src.parameter data/raw/snapshots_2026-11-09/<Snapshot 15:57>.sql
# 4. Testdatensätze (Konkurrenzfall liest die Parametertabelle aus Schritt 3)
python -m src.testdatensatz data/raw/snapshots_2026-11-09/<Snapshot 15:57>.sql
# 5. Sensitivitätsszenarien anzeigen (Datei liegt fest im Repo)
python -m src.sensitivitaet
# 6. Prüfung: Selbsttest und Ereignisprotokolle
python -m src.pruefung --selbsttest
python -m src.pruefung --protokoll ergebnisse/ereignisprotokoll_fifo_konkurrenz.csv
# 7. Endprüfung aller Ereignisprotokolle in einem Durchgang (Sonderparameter: data/pruefung_sonderparameter.csv)
python -m src.pruefung_alle
# 8. Gegenprüfung der M5-Läufe: Vollständigkeit, Mengenbilanz, Fahrzeiten, Entzug (Befunde: docs/gegenpruefung-m5.md)
python -m src.gegenpruefung_m5
python -m src.gegenpruefung_m5 --selbsttest   # eingebaute Fehler müssen erkannt werden
```

Kurze Erklärung von Prüfprogramm, Selbsttest und Gegenprüfung mit möglichen Rückfragen: [`docs/erklaerung-pruefprogramm.md`](docs/erklaerung-pruefprogramm.md).

`python -m src.pruefung_alle` schreibt `ergebnisse/pruefbericht_alle.csv` und `ergebnisse/pruefbericht_alle.md`
und endet mit Rückgabewert 1, sobald ein Protokoll Verstöße hat oder nicht lesbar ist
(Erläuterung: `docs/pruefprogramm.md`, Abschnitt „Aufruf“).

`python -m src.datenqualitaet` macht nur generische Prüfungen (fehlende Werte, Duplikate)
für einen CSV-Export. Für die Snapshots braucht es `--export data/processed/snapshots/<Name>`
(CSV-Ordner aus Schritt 1); ohne `--export` sucht es den neuesten Ordner unter `data/raw/`.
Die fachlichen Prüfungen für die Snapshots stehen in `src/datenqualitaet_snapshots.py`.
Erläuterung der Befunde: `docs/datenqualitaet.md`. Bedeutung der genutzten MES-Felder und der Spalten
aller eigenen CSV-Dateien (Testdaten, Ereignisprotokoll): `docs/datenwoerterbuch.md`.
