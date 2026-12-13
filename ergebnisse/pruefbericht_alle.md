# Prüfbericht aller Ereignisprotokolle

Erzeugt mit dem unabhängigen Prüfprogramm (`src/pruefung.py`, Regeln P1–P12: `docs/pruefprogramm.md`). Nicht von Hand bearbeiten, sondern neu erzeugen.

- **Datum:** 13.12.2026 12:15:04 Mitteleuropäische Zeit
- **Commit:** 0837256370b7d21e3f8870580d0b62973e0d2b65
- **Aufruf:** `python -m src.pruefung_alle`
- **Protokolle:** 39 Dateien `ereignisprotokoll_*.csv` in `ergebnisse`
- **Standard-Umlaufzeit:** RASS1=150 s RASS2=150 s RASS3=150 s (`UMLAUFZEIT` in `src/pruefung.py`, ⚠ ANNAHME W1)
- **Sonderparameter:** `data/pruefung_sonderparameter.csv` (Einträge: 1)
- **Python:** 3.14.0

| Datei | Regel | Szenario | Ereignisse | Umlaufzeit (s) | P5-Modus | Status | Verstöße | Nicht prüfbar | Offen am Laufende |
|---|---|---|---:|---|---|---|---:|---|---:|
| ereignisprotokoll_fifo_basisfall.csv | fifo | basisfall | 141 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_fifo_basisfall_hoch.csv | fifo | basisfall_hoch | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_fifo_basisfall_niedrig.csv | fifo | basisfall_niedrig | 132 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_fifo_konkurrenz.csv | fifo | konkurrenz | 28 | RASS1=150 RASS2=150 RASS3=150 | bedingt | ok | 0 | P6, P7, P8, P9, P10, P12, P5 bedingt | 0 |
| ereignisprotokoll_fifo_regelvergleich.csv | fifo | regelvergleich | 23 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 1 |
| ereignisprotokoll_fifo_stressfall_1.csv | fifo | stressfall_1 | 132 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_fifo_stressfall_1_hoch.csv | fifo | stressfall_1_hoch | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_fifo_stressfall_1_niedrig.csv | fifo | stressfall_1_niedrig | 132 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_fifo_stressfall_2.csv | fifo | stressfall_2 | 153 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |
| ereignisprotokoll_fifo_stressfall_2_hoch.csv | fifo | stressfall_2_hoch | 162 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |
| ereignisprotokoll_fifo_stressfall_2_niedrig.csv | fifo | stressfall_2_niedrig | 144 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |
| ereignisprotokoll_fifo_t1.csv | fifo | t1 | 12 | RASS1=150 RASS2=150 RASS3=150 | saetze | ok | 0 | P12 | 1 |
| ereignisprotokoll_fifo_t2.csv | fifo | t2 | 15 | RASS1=20 RASS2=150 RASS3=150 ⚑ | saetze | ok | 0 | P12 | 1 |
| ereignisprotokoll_fifo_t3.csv | fifo | t3 | 12 | RASS1=150 RASS2=150 RASS3=150 | saetze | ok | 0 | P12 | 1 |
| ereignisprotokoll_fifo_t4.csv | fifo | t4 | 14 | RASS1=150 RASS2=150 RASS3=150 | saetze | ok | 0 | P6, P7, P8, P9, P10, P12 | 2 |
| ereignisprotokoll_fifo_t5.csv | fifo | t5 | 28 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 2 |
| ereignisprotokoll_fifo_t6a.csv | fifo | t6a | 10 | RASS1=150 RASS2=150 RASS3=150 | saetze | ok | 0 | P6, P7, P8, P9, P12 | 2 |
| ereignisprotokoll_fifo_t6b.csv | fifo | t6b | 29 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_fifo_t7.csv | fifo | t7 | 17 | RASS1=150 RASS2=150 RASS3=150 | saetze | ok | 0 | P6, P7, P8, P9, P10 | 2 |
| ereignisprotokoll_gesamt_basisfall.csv | gesamt | basisfall | 141 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_gesamt_basisfall_hoch.csv | gesamt | basisfall_hoch | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_gesamt_basisfall_niedrig.csv | gesamt | basisfall_niedrig | 132 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_gesamt_konkurrenz.csv | gesamt | konkurrenz | 28 | RASS1=150 RASS2=150 RASS3=150 | bedingt | ok | 0 | P6, P7, P8, P9, P10, P12, P5 bedingt | 0 |
| ereignisprotokoll_gesamt_stressfall_1.csv | gesamt | stressfall_1 | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_gesamt_stressfall_1_hoch.csv | gesamt | stressfall_1_hoch | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_gesamt_stressfall_1_niedrig.csv | gesamt | stressfall_1_niedrig | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_gesamt_stressfall_2.csv | gesamt | stressfall_2 | 153 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |
| ereignisprotokoll_gesamt_stressfall_2_hoch.csv | gesamt | stressfall_2_hoch | 162 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |
| ereignisprotokoll_gesamt_stressfall_2_niedrig.csv | gesamt | stressfall_2_niedrig | 144 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |
| ereignisprotokoll_produktion_basisfall.csv | produktion | basisfall | 141 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_produktion_basisfall_hoch.csv | produktion | basisfall_hoch | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_produktion_basisfall_niedrig.csv | produktion | basisfall_niedrig | 132 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_produktion_regelvergleich.csv | produktion | regelvergleich | 20 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 1 |
| ereignisprotokoll_produktion_stressfall_1.csv | produktion | stressfall_1 | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_produktion_stressfall_1_hoch.csv | produktion | stressfall_1_hoch | 168 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_produktion_stressfall_1_niedrig.csv | produktion | stressfall_1_niedrig | 150 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | P12 | 0 |
| ereignisprotokoll_produktion_stressfall_2.csv | produktion | stressfall_2 | 153 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |
| ereignisprotokoll_produktion_stressfall_2_hoch.csv | produktion | stressfall_2_hoch | 162 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |
| ereignisprotokoll_produktion_stressfall_2_niedrig.csv | produktion | stressfall_2_niedrig | 144 | RASS1=150 RASS2=150 RASS3=150 | box_entnommen | ok | 0 | – | 0 |

⚑ = Sonderparameter aus der Konfigurationsdatei. P5-Modus: siehe `docs/pruefprogramm.md`, Abschnitt 5 (Annahme zu P5).

## Einzelheiten

### ereignisprotokoll_fifo_regelvergleich.csv

- Offen am Laufende: Box L1: Restmaterial {'800': 1} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t1.csv

- Offen am Laufende: Box L1: Restmaterial {'800': 2, '814': 2} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t2.csv

- Sonderparameter: umlaufzeit_RASS1=20 (Zeile 2)
- Offen am Laufende: Box L1: Restmaterial {'800': 2, '814': 2} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t3.csv

- Offen am Laufende: Box L1: Restmaterial {'800': 2, '814': 2} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t4.csv

- Offen am Laufende: Box L1: Restmaterial {'800': 3, '814': 3} (Zugang = Verbrauch + Rest)
- Offen am Laufende: Box L2: Restmaterial {'800': 3, '814': 3} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t5.csv

- Offen am Laufende: Box L2: Restmaterial {'800': 1, '814': 1} (Zugang = Verbrauch + Rest)
- Offen am Laufende: Box L3: Restmaterial {'800': 1, '814': 1} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t6a.csv

- Offen am Laufende: Werkstück P1.1 nach Weiterfahrt an RASS1 nicht zurückgekehrt (erwartet 170 s)
- Offen am Laufende: Box L1: Restmaterial {'800': 1} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_fifo_t7.csv

- Offen am Laufende: Box L1: Restmaterial {'800': 3, '814': 3} (Zugang = Verbrauch + Rest)
- Offen am Laufende: Box L2: Restmaterial {'800': 3, '814': 3} (Zugang = Verbrauch + Rest)

### ereignisprotokoll_produktion_regelvergleich.csv

- Offen am Laufende: Box L1: Restmaterial {'800': 1} (Zugang = Verbrauch + Rest)
