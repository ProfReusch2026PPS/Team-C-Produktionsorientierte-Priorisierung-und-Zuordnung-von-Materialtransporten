# Unabhängige Gegenprüfung der M5-Versuchsläufe (Stand 14.12.2026)

Arbeitspaket A (Viola). Auftrag: [`docs/m5-uebergabe.md`](m5-uebergabe.md), Abschnitt „Für Viola – unabhängige Gegenprüfung“. Geprüft wird der Stand von `main` nach PR #15. Die Bewertung der Regeln gehört zu Arbeitspaket B. Hier stehen nur geprüfte Befunde.

**Quellen, in dieser Reihenfolge:** Repository (`main`), Aufgabenstellung `Pruefungsprojekte_IoT_Factory_Studierende.pdf` (Stand 30.10.2026), MES-Snapshots vom 09.11.2026 (lokal, nicht im Repository).

**Werkzeuge:**
- [`src/gegenpruefung_m5.py`](../src/gegenpruefung_m5.py) prüft die 27 Läufe aus [`ergebnisse/fahrzeitvergleich.csv`](../ergebnisse/fahrzeitvergleich.csv) und schreibt [`ergebnisse/gegenpruefung_m5.csv`](../ergebnisse/gegenpruefung_m5.csv). Das Skript liest nur die Protokolle und die Eingabedaten. Es nutzt weder Planer noch Simulation noch `src/pruefung.py`, damit die Gegenprüfung eine zweite, getrennte Rechnung ist.
- `src/pruefung.py` und `src/pruefung_alle.py` (Regeln P1–P12, [`docs/pruefprogramm.md`](pruefprogramm.md)).

```
python -m src.gegenpruefung_m5               # 27 Läufe -> ergebnisse/gegenpruefung_m5.csv, Rückgabewert 0 = keine Abweichung
python -m src.gegenpruefung_m5 --selbsttest  # 9 Fälle: eingebaute Fehler müssen als Abweichung erscheinen
```

**Ergebnis in Kürze:** Alle 27 Läufe sind vollständig und mengengerecht, die Kennzahlen in `fahrzeitvergleich.csv` stimmen. Die Eingaben passen zu Parametertabelle, Fahrzeitstufen und Referenzpaket. Eine inhaltliche Abweichung betrifft A07: Der Weg RASS2 → RASS3 ist im Modell 30 s, in den MES-Daten mindestens 39 s. Zwei materialbedingt verpasste Besuche an RASS3 liegen weniger als 9 s vor der Materialankunft, also innerhalb dieser Differenz (Abschnitt 2). Die Kapazität der Übergabeplätze ist in keinem M5-Lauf bindend (Abschnitt 3).

## 1. Eingaben gegen Grundlagen

| Gegenstand | Ergebnis | Fundstelle |
|---|---|---|
| Fahrzeiten Basis 123/132/141 s | bestätigt: `fahrzeiten.csv` in `basisfall`, `stressfall_1` und `stressfall_2` = Parameter `fahrzeit_PICKSORT_RASS1` bis `_RASS3` = `AP-fahrzeit-basis` = Referenzpaket, Tabelle in Abschnitt 2 | `ergebnisse/parametertabelle.csv`; `data/testdaten/sensitivitaet/szenarien.csv`; `docs/referenzpaket-team-c.md`, „2. Ressourcen, Material und Zeiten“ |
| Fahrzeiten niedrig 96/103/110 s und hoch 161/172/184 s | bestätigt: Median × 0,7786 bzw. × 1,3053, gerundet, wie in `szenarien.csv` angegeben (Faktoren aus `fahrzeit_sensitivitaet`, Q1 102 s, Median 131 s, Q3 171 s). In allen 27 Läufen entspricht jede Last- und Leerfahrt der Stufe (Spalte `fahrten_abweichend` leer) | `szenarien.csv`, Zeilen `AP-fahrzeit-*`; `parametertabelle.csv`, `fahrzeit_sensitivitaet`; Referenzpaket, „6. Was vor der abschließenden Auswertung zu prüfen ist“ |
| Montagedauern 136/121/63 s | bestätigt in `werkstueckbedarf.csv` (alle drei Versuche) und in allen 27 Protokollen (Dauer `montage_start` bis `montage_ende`, Spalte `montagedauer_abweichend` leer) | `parametertabelle.csv`, `montagedauer_RASS1` bis `_RASS3`; `szenarien.csv`, `montagedauer_*` |
| Boxplätze 2 je RASS | bestätigt (`KAPAZITAET = 2` in `src/pruefung.py`, Referenzpaket A05) | `parametertabelle.csv`, `boxplaetze_RASS1` bis `_RASS3` |
| Bedarfe | bestätigt: 18 Werkstück-Stations-Paare, Ankünfte an RASS1 ab 200 s im Takt 180 s, in allen drei Versuchen gleich. Positionen je Box = Sätze × Teile je Satz (6/6/3), höchstens 8 Plätze | `werkstueckbedarf.csv`, `lieferungen.csv`; Referenzpaket, „5. Eingaben und Nachweise“ |
| Bereitschaft Stressfall 1 | bestätigt: nur L2, L3, L4 weichen vom Basisfall ab (alle bei 180 s) | `data/testdaten/stressfall_1/lieferungen.csv`; `docs/simpy-arbeitsplan.md`, „Meilensteine“, M5 |
| Entzug Stressfall 2 | bestätigt: R24, Anforderung 180 s, Dauer 540 s | `data/testdaten/stressfall_2/fahrzeugentzug.csv`; `docs/m5-uebergabe.md`, „Für Viola – unabhängige Gegenprüfung“ |
| Quellangabe `lieferungen.csv` in Stressfall 2 | **Hinweis:** Spalte `quelle` lautet „Szenarioannahme Basisfall“. Inhaltlich richtig, weil Stressfall 2 die Basisfalldaten übernimmt, aber missverständlich | `data/testdaten/stressfall_2/lieferungen.csv`; `docs/simpy-arbeitsplan.md`, „Meilensteine“, M5 |
| Quellangabe `eingangsdaten` der AP-Szenarien | **Abweichung (veraltet), korrigiert am 14.12.2026:** stand „noch anzulegen; wer sie anlegt, ist offen“, obwohl die Daten seit M5 vorliegen; jetzt mit Verweis auf die Testdaten von Moritz (PR #14, #15) | `szenarien.csv`, Zeilen `AP-fahrzeit-*`, Parameter `eingangsdaten` |
| Erwartete Selbsttestfälle | **Abweichung (veraltet nach diesem Branch):** 26 Fälle; mit den Ergänzungen in `src/pruefung.py` sind es 30 | `docs/m5-uebergabe.md`, „Reproduktion ab Projektwurzel“ |

## 2. Annahmen des Referenzpakets gegen eigene Auswertungen

| Annahme | Ergebnis | Fundstelle |
|---|---|---|
| A03 Fahrzeiten als Mediane „Box fertig bis gebucht“, symmetrisch, Be-/Entladung 0 s | bestätigt, wie in der Parametertabelle hergeleitet; dort als Obergrenze der Fahrt gekennzeichnet (enthält Warten auf Fahrzeug und Übergabe) | `parametertabelle.csv`, `fahrzeit_PICKSORT_*`, `beladen_entladen` |
| A05 zwei Plätze je RASS, „drei beobachtete Fälle“ sprechen für eine volle Box | bestätigt: je ein Fall pro Station, zusammen drei | `docs/pruefprogramm.md`, „5. Grenzen“, Beobachtung zu den Boxplätzen; `parametertabelle.csv`, `boxplaetze_*` |
| A06 Platz frei unmittelbar nach dem letzten `montage_ende`, Platzwechsel „rund 5–6 s später“ | bestätigt: 6 s, 5 s und 5 s (RASS1, RASS2, RASS3). Spannung, die A05 bereits benennt: In denselben Fällen blieb die leere Box noch 1,5–8,5 min auf Position 1 stehen. Bei zwei Plätzen für volle Boxen und sofortiger Freigabe bildet das Modell diese Belegung nicht ab | `docs/pruefprogramm.md`, „5. Grenzen“, Beobachtung zu den Boxplätzen |
| A06 Beispiel T5 (R24 wartet 50–57 s, Verbrauch bei 52 s) | bestätigt | `ergebnisse/ereignisprotokoll_fifo_t5.csv` |
| A07 Weg RASS1 → RASS2 = 30 s | bestätigt als untere Grenze: MES-Daten Ende RASS1 bis Start RASS2 mindestens 30 s, 5-%-Quantil 32 s (n = 85). Verweildauer an Messen Median 2 s | `ergebnisse/uebergangszeiten_stationen.csv`, Zeilen „RASS1 -> RASS2“ und „Verweildauer Messen“ |
| A07 Weg RASS2 → RASS3 = 30 s | **Abweichung:** MES-Daten Ende RASS2 bis Start RASS3 mindestens 39 s, 5-%-Quantil 41 s, 10-%-Quantil 43 s (n = 79). Die Differenz erklärt sich durch die Verweildauer an der Kamera, Median 12 s (Q1 11 s, Minimum 10 s, n = 86), die A07 ausdrücklich ausblendet. Ableitung aus den Minima: RASS2 → Kamera 12 s + Kamera 10 s + Kamera → RASS3 15 s = 37 s (beobachtet mindestens 39 s); RASS1 → Messen 12 s + Messen 1 s + Messen → RASS2 15 s = 28 s (beobachtet mindestens 30 s) | `ergebnisse/uebergangszeiten_stationen.csv`, Zeilen „RASS2 -> RASS3“ und „Verweildauer Kamera“; `docs/referenzpaket-team-c.md`, „3. Werkstückweg und Montagepriorität“, A07 |
| A07 „gemessene Übergänge von 387 s und 210 s“ | bestätigt: Mediane Messen → RASS2 und Kamera → RASS3, als nicht verwendbar gekennzeichnet (enthalten Materialwartezeit) | `ergebnisse/uebergangszeiten_stationen.csv` |
| A08 Wiederkehr nach 150 s | in allen 27 Läufen eingehalten (Spalte `wiederkehr_abweichend` leer); Wert selbst bleibt ⚠ ANNAHME W1, Weg an Station 10 offen (150 oder 195 s) | `parametertabelle.csv`, `umlaufzeit_RASS1_bis_RASS3`; Referenzpaket, A08 |

**Rechenweg:** Funktion `uebergaenge` in `src/datenqualitaet_snapshots.py` (seit 14.12.2026 erweitert), letzter Snapshot (15:57), `tblfinstep`, nur WPNo 1000. Zeitspanne je Auftragsposition und Ressource von erstem Start bis letztem Ende; Abstände über 1 h und negative Abstände entfernt. Neu sind die Wege über zwei Abschnitte (Ende RASS bis Start nächste RASS), die Verweildauer an Messen (ResourceID 3) und Kamera (ResourceID 5) sowie die Spalten `min_s`, `p05_s`, `p10_s`. Die Wege RASS zu RASS enthalten Materialwartezeit, deshalb zählen nur Minimum und untere Quantile als kürzester Weg. Die übrigen Ergebnisdateien des Skripts blieben beim Neuerzeugen am 14.12.2026 unverändert.

**Wirkung auf die Läufe (nur Hinweis, nicht nachgerechnet):** Materialbedingt verpasste Besuche an RASS3 liegen in mehreren Läufen knapp vor der Materialankunft. Bei einem Weg von 39 s (9 s mehr als im Modell) käme das Werkstück in den ersten beiden Fällen der Tabelle erst nach dem Material an, bei 41 s (5-%-Quantil) auch im dritten. Der vierte Fall (19 s) bliebe auch bei 43 s (10-%-Quantil) ein verpasster Besuch.

| Lauf | Werkstück an RASS3 | Material da | Abstand |
|---|---:|---:|---:|
| Stressfall 2, Basis, alle drei Regeln | P2.1 bei 1.207 s | L6 bei 1.209 s | 2 s |
| Stressfall 1, hoch, FIFO | P1.1 bei 517 s | L3 bei 525 s | 8 s |
| Basisfall, hoch, alle drei Regeln | P2.1 bei 1.207 s | L6 bei 1.218 s | 11 s |
| Stressfall 1, hoch, Produktion | P1.1 bei 667 s | L3 bei 686 s | 19 s |

Ob diese Besuche bei 39–43 s tatsächlich gelingen, zeigt nur ein neuer Lauf, weil sich auch Planung und Folgebesuche verschieben. Das Beispiel 2 der Übergabe („Die zwei Sekunden Differenz kosten einen Umlauf“) hängt damit an A07.

## 3. Vollständigkeit und Mengenbilanz (27 Läufe)

| Prüfung | Ergebnis |
|---|---|
| Alle 6 Lieferungen genau einmal zugeordnet und genau einmal an die Zielstation übergeben; `lieferbereit` mit Zeit und Sätzen wie `lieferungen.csv` | bestätigt, 27/27 |
| Alle 18 Werkstück-Stations-Paare genau einmal begonnen und beendet | bestätigt, 27/27 |
| Mengenbilanz je Box: Zugang aus den reservierten Sätzen = Verbrauch + Rest | bestätigt, 6/6 Boxen in allen Läufen, Rest jeweils 0 |
| Letztes Montageende und verpasste Bearbeitungen je Grund wie in `fahrzeitvergleich.csv` | bestätigt, 27/27 |
| Wartezeit am vollen Übergabeplatz | 0 s in allen Läufen: Kein Fahrzeug muss an einem vollen Übergabeplatz warten |

**Kapazität der Übergabeplätze:** In keinem der 27 Läufe muss ein Fahrzeug an einem vollen Übergabeplatz warten (Spalte `wartezeit_uebergabeplatz_s` überall 0). Die Unsicherheit zu A05 (zwei oder eine volle Box je RASS) und A06 (Freigabe sofort oder 5–6 s später) wirkt sich bei zwei Plätzen deshalb nicht auf die M5-Ergebnisse aus. Ob das bei nur einem Platz so bliebe, ist nicht gerechnet.

**Gegenproben (Selbsttest der Gegenprüfung):** `python -m src.gegenpruefung_m5 --selbsttest` baut in eine Kopie von Stressfall 2 (FIFO, Basis) nur im Speicher je einen Fehler ein: fehlendes Montageende, fehlende Komponente, Zuordnung an R24 während des Entzugs, um 3 s verlängerte Lastfahrt, fehlende Abholung, doppelte Übergabe, um 60 s verkürzter Entzug, fehlende Wiederkehr. Jeder Fehler erscheint als Abweichung; die unveränderte Kopie bleibt ohne Abweichung (Stand 14.12.2026: 9 Fälle bestanden).

## 4. Stressfall 2: Fahrzeugentzug von R24

| Fahrzeitstufe | Anforderung | Beginn (= Freigabe von R24) | Ende | Dauer | erwartet | Zuordnung an R24 im Entzug |
|---|---:|---:|---:|---:|---|---|
| niedrig | 180 s | 326 s | 866 s | 540 s | 326–866 s | keine |
| Basis | 180 s | 387 s | 927 s | 540 s | 387–927 s | keine |
| hoch | 180 s | 506 s | 1.046 s | 540 s | 506–1.046 s | keine |

Gleiches Ergebnis für alle drei Regeln. R24 ist bei der Anforderung an L3 gebunden, und der Entzug beginnt genau mit dem `fahrzeug_frei` nach dieser Lieferung (Referenzpaket A12). In der Basisstufe wird R24 bei 927 s, im Moment der Rückkehr, sofort L6 zugeordnet. Das ist zulässig, weil die Sperre mit `fahrzeug_zurueck` endet.

**P12 greift:** Die Sammelprüfung meldet P12 in Stressfall 2 nicht als „nicht prüfbar“ (`ergebnisse/pruefbericht_alle.md`), die Läufe sind ohne Verstoß. Gegenprobe (am 14.12.2026 nur im Speicher ausgeführt, nicht im Repository hinterlegt): Eine zusätzliche Zuordnung an R24 bei 500 s meldet P12 (und P2 als Folge bei 927 s). Ein auf 180 s vorgezogener Entzug, während R24 an L3 gebunden ist, meldet P12. Dieselben zwei Fehlerarten decken die Selbsttestfälle „Zuordnung während Entzug“ und „Entzug eines gebundenen Fahrzeugs“ in `src/pruefung.py` reproduzierbar ab. Die Dauer und den Beginn nach der Freigabe prüft P12 nicht, das übernimmt `src/gegenpruefung_m5.py`.

## 5. Stressfall 1: FIFO endet bei 1.480 s, Gesamt und Produktion bei 1.630 s

Bestätigt aus den Protokollen (`ereignisprotokoll_<regel>_stressfall_1.csv`).

1. **Ausgangslage bei 180 s:** L2 (RASS2), L3 (RASS3) und L4 (RASS1) werden gleichzeitig bereit. R24 steht nach L1 an RASS1 (frei seit 123 s), R25 steht an PICKSORT.
2. **Zuordnung:**
   - FIFO: L2 an R25, L3 an R24. L2 ist bei 312 s an RASS2.
   - Gesamt: L2 an R24, L3 an R25. L2 ist bei 435 s an RASS2.
   - Produktion: L4 an R25, L2 an R24. L2 ist ebenfalls bei 435 s an RASS2.
3. **Verpasster Besuch:** P1.1 beendet RASS1 bei 336 s und erreicht RASS2 bei 366 s. Bei FIFO ist L2 da, die Montage beginnt sofort. Bei Gesamt und Produktion fehlt L2: `bearbeitung_verpasst` mit `grund=material`, Weiterfahrt, Wiederkehr bei 516 s.
4. **Folge an RASS2:** Die Montage von P1.1 läuft nun von 516 bis 637 s. Die nächsten Werkstücke kommen weiter im 180-s-Takt (546, 726, 906, 1.086, 1.266 s) und treffen jeweils 30 s nach dem Montagebeginn des Vorgängers ein, während die Station noch 121 s belegt ist. Jedes verpasst einmal mit `grund=station_belegt` und kehrt 150 s später zurück. Das sind fünf weitere verpasste Besuche, der Versatz von 150 s bleibt bis zum Ende bestehen.
5. **Ende:** Die letzte Montage an RASS2 endet bei 1.537 s statt 1.387 s, das letzte Montageende an RASS3 (P2.3) bei 1.630 s statt 1.480 s.

**Feststellung zur Gesamtregel (ohne Bewertung):** Bei 180 s haben alle Paarungen dieselbe Leerfahrtsumme von 123 s. Eines der beiden Fahrzeuge muss von RASS1 zurück nach PICKSORT, das andere steht dort. Die Gesamtregel wählt deshalb nach der Gleichstandsregel die erste Kombination der Enumeration (R24 mit L2), nicht nach einer kürzeren Leerfahrt (`src/planer.py`, `regel_gesamt`; Referenzpaket A10). Die Bewertung gehört zu Arbeitspaket B.

## 6. Grenzen der Gegenprüfung

- Geprüft sind die Protokolle, die im Repository liegen. Ob die Simulation sie so erzeugt, prüft `src/fahrzeitvergleich.py`. Die SimPy-Modelltests (`python -m unittest discover -s src -t .`) konnten in dieser Umgebung nicht laufen, weil SimPy fehlt.
- Fahrzeiten sind nur über PICKSORT festgelegt (Referenzpaket A03). Eine Fahrt zwischen zwei Stationen ohne PICKSORT käme in M5 nicht vor und würde als Abweichung gemeldet.
- Die Wiederkehrprüfung nutzt 150 s für alle Stationen (⚠ ANNAHME W1).
- Die Bedarfe je Werkstück (`BEDARF`) sind für RASS1 und RASS3 abgeleitet (`docs/pruefprogramm.md`, „2. Parameter“).
