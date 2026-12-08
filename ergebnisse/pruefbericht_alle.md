# Prüfbericht aller Ereignisprotokolle

Erzeugt mit dem unabhängigen Prüfprogramm (`src/pruefung.py`, Regeln P1–P12: `docs/pruefprogramm.md`). Nicht von Hand bearbeiten, sondern neu erzeugen.

- **Datum:** 08.12.2026 13:33:36 CET
- **Commit:** e5f9e3ae4994e7e63f9255f228e94f848c8c1fdf
- **Aufruf:** `python -m src.pruefung_alle`
- **Protokolle:** 5 Dateien `ereignisprotokoll_*.csv` in `ergebnisse`
- **Standard-Umlaufzeit:** RASS1=150 s RASS2=150 s RASS3=150 s (`UMLAUFZEIT` in `src/pruefung.py`, ⚠ ANNAHME W1)
- **Sonderparameter:** `data/pruefung_sonderparameter.csv` (Einträge: 1)
- **Python:** 3.13.18

| Datei | Regel | Szenario | Ereignisse | Umlaufzeit (s) | P5-Modus | Status | Verstöße | Nicht prüfbar | Offen am Laufende |
|---|---|---|---:|---|---|---|---:|---|---:|
| ereignisprotokoll_fifo_konkurrenz.csv | fifo | konkurrenz | 28 | RASS1=150 RASS2=150 RASS3=150 | bedingt | ok | 0 | P6, P7, P8, P9, P10, P12, P5 bedingt | 0 |
| ereignisprotokoll_fifo_t1.csv | fifo | t1 | 12 | RASS1=150 RASS2=150 RASS3=150 | saetze | ok | 0 | P12 | 1 |
| ereignisprotokoll_fifo_t2.csv | fifo | t2 | 15 | RASS1=20 RASS2=150 RASS3=150 ⚑ | saetze | ok | 0 | P12 | 1 |
| ereignisprotokoll_fifo_t4.csv | fifo | t4 | 14 | RASS1=150 RASS2=150 RASS3=150 | saetze | ok | 0 | P6, P7, P8, P9, P10, P12 | 2 |
| ereignisprotokoll_gesamt_konkurrenz.csv | gesamt | konkurrenz | 28 | RASS1=150 RASS2=150 RASS3=150 | bedingt | ok | 0 | P6, P7, P8, P9, P10, P12, P5 bedingt | 0 |

⚑ = Sonderparameter aus der Konfigurationsdatei. P5-Modus: siehe `docs/pruefprogramm.md`, Abschnitt 5 (Annahme zu P5).

## Einzelheiten

### ereignisprotokoll_fifo_t1.csv

- Offen am Laufende: Box L1: Restmaterial {'800': 2, '814': 2} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t2.csv

- Sonderparameter: umlaufzeit_RASS1=20 (Zeile 2)
- Offen am Laufende: Box L1: Restmaterial {'800': 2, '814': 2} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t4.csv

- Offen am Laufende: Box L1: Restmaterial {'800': 3, '814': 3} (Zugang = Verbrauch + Rest)
- Offen am Laufende: Box L2: Restmaterial {'800': 3, '814': 3} (Zugang = Verbrauch + Rest)
