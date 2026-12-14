# Unabhängiges Prüfprogramm (Stand 14.12.2026)

Arbeitspaket A (Viola). Code: [`src/pruefung.py`](../src/pruefung.py). Die Prüfung liest nur das Ereignisprotokoll (Zeit, Ereignis, Identität, Ressource, Zustand) und nutzt weder Planer noch Simulation.

**Geprüfte Quellen, in dieser Reihenfolge:** `README.md`, `docs/`, `ergebnisse/`, `src/` im Repo; Aufgabenstellung `Pruefungsprojekte_IoT_Factory_Studierende.pdf` (Stand 30.10.2026); MES-Snapshots vom 09.11.2026 (lokal).

## 1. Regeln im Überblick

| Regel | Prüft | Stand | Fundstelle |
|---|---|---|---|
| P1 | Jede Lieferung höchstens einmal zugeordnet | bisher | README, Abschnitt „Unabhängige Prüfungen“ (Aufgaben- und Fahrzeugbindung); Aufgabenstellung S. 7 („Doppelbindungen“) |
| P2 | Kein Fahrzeug gleichzeitig an zwei Lieferungen gebunden | bisher | README, Abschnitt „Unabhängige Prüfungen“ (Aufgaben- und Fahrzeugbindung); Aufgabenstellung S. 7 |
| P3 | Material an der Station erst nach Zuordnung | bisher | README, Abschnitt „Unabhängige Prüfungen“ (bindende Transporte) |
| P4 | Zuordnung erst nach Lieferbereitschaft | bisher | README, Abschnitt „Unabhängige Prüfungen“ (bindende Transporte) |
| **P5** | Übergabeplätze: höchstens 2 Boxen gleichzeitig je Station; Box nur entnehmen, wenn sie dort steht, **und nicht, solange eine Montage aus dieser Box läuft** (Referenzpaket A06, Variante B: Platz frei unmittelbar nach dem letzten `montage_ende` aus der Box; neu 13.12.2026). Ein Platz wird frei bei `box_entnommen`; **fehlt dieses Ereignis, sobald alle Sätze der Box verbraucht sind (⚠ ANNAHME, Abschnitt 5).** Nur wenn weder `box_entnommen` noch für alle Boxen `saetze=…` im Protokoll steht, „bedingt prüfbar“ (sonst würden Plätze nie frei und es entstünden falsche Verstöße) | **neu** | README, Abschnitt „Unabhängige Prüfungen“ (Übergabekapazitäten); Aufgabenstellung S. 5 („Übergabeplätze haben begrenzte Kapazitäten“); Kapazität: `ergebnisse/parametertabelle.csv`, Parameter `boxplaetze_RASS1` bis `_RASS3`; Freigabe: [`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A06 |
| **P6** | **Satzvorhandensein und Boxbelegung:** Montage nur, wenn eine Box mit einem Satz für das Werkstück an der Station steht und der Satz noch nicht verbraucht ist; Box für eine bekannte Station, nicht mehr Teile als Plätze. **Ein unvollständiger Satz** (Angabe `inhalt.<Werkstück>` in `lieferbereit` ohne alle Teile des Bedarfs) gilt als nicht vorhanden: Montage daraus ist ein Verstoß, eine verpasste Bearbeitung mit Grund `material` ist zutreffend (Moritz, T6a, 11.12.2026). Prüft **Anzahl und Station, nicht die Teilenummern** (das macht P7) | **neu** | README, Abschnitt „Unabhängige Prüfungen“ (Vollständigkeit der Materialsätze); Aufgabenstellung S. 5 („Montage setzt einen vollständigen Materialsatz in der zulässigen Box voraus“); Satzbindung: `docs/montage-rass2-boxinhalt-wiederkehr.md`; kein Teilverbrauch: [`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A04 |
| **P7** | Mengenbilanz: je Montage nur während der eigenen Montage, nur zulässige Teilenummern aus der Montagebox, bei Montageende genau der Bedarf; **je Box** Verbrauch je Teilenummer höchstens Zugang (Zugang = Verbrauch + Rest, Rest wird als offene Einheit gemeldet) | **neu** | README, Abschnitt „Unabhängige Prüfungen“ (Mengenbilanz); Aufgabenstellung S. 5 („Prüfen Sie Mengenbilanz …“) und S. 7 („Mengen“) |
| **P8** | Vorgängerfolge RASS1 → RASS2 → RASS3; Montageende nur nach Montagestart; **keine Ankunft desselben Werkstücks an einer anderen Station, solange seine Montage läuft** (Moritz, 11.12.2026) | **neu** | README, Abschnitt „Unabhängige Prüfungen“ (Vorgängerfolge); Aufgabenstellung S. 7 („Vorgängerbeziehungen“); Reihenfolge: MES `tblstepdef`, WPNo 1000; Ankunft während Montage: [`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A08 (letzter Satz) |
| **P9** | Höchstens eine Montage gleichzeitig je Station | **neu** | README, Abschnitt „Unabhängige Prüfungen“ (Ressourcenkapazitäten); Aufgabenstellung S. 7 („Kapazitäten“) |
| **P10** | Montage nur bei Ankunft (kein wartendes Werkstück); verpasste Bearbeitung nur bei Ankunft und **mit zutreffendem Grund** (`material`: Satz fehlt, `station_belegt`: Station belegt, `vorgaenger`: Vorgänger nicht fertig, vgl. T6 in `docs/simpy-arbeitsplan.md`; an einer Station ohne bekannten Vorgänger wie RASS1 „nicht prüfbar“ statt Fehler); danach Weiterfahrt; Wiederkehr nach der **Umlaufzeit der Station** (nur wo festgelegt, sonst „nicht prüfbar“) | **neu** | README, Abschnitt „Unabhängige Prüfungen“ (Zustandsübergänge, Weiterfahrt und Wiederkehr); Aufgabenstellung S. 5 („Fehlendes Material darf nicht automatisch ein vor der Station wartendes Werkstück erzeugen“, „Weiterfahr- und Wiederkehrregel“) |
| **P11** | Bindende Transporte: Abholung (`ankunft_abholort`), Beladen, Ankunft und Lieferung mit dem zugeordneten Fahrzeug; Lieferung an die Zielstation | **neu** | README, Abschnitt „Unabhängige Prüfungen“ (bindende Transporte); Aufgabenstellung S. 4 („beauftragte Transporte bleiben bindend“) |
| **P12** | Fahrzeugentzug nur im freien Zustand; während des Entzugs keine Zuordnung | **neu** | README, Abschnitt „Unabhängige Prüfungen“ (Verfügbarkeitsgrenzen); Aufgabenstellung S. 5 („Fahrzeuge werden nur im freien Zustand vorübergehend entzogen“) |

Vor der Erweiterung waren nur P1–P4 abgedeckt (Transportbindung). P11 erweitert P3 und P4, P9 und P12 ergänzen die Doppelbindung P2 um Stationen und Entzug.

Zusätzlich meldet das Programm **offene Einheiten am Laufende** (nicht gelieferte Lieferungen, laufende Montagen, nicht zurückgekehrte Werkstücke, entzogene Fahrzeuge, Restmaterial in Boxen), wie es Aufgabenstellung S. 7 verlangt („Berichten Sie offene Einheiten und deren Zustand“). Das sind Hinweise, keine Fehler.

## 2. Parameter

| Parameter | Wert | Quelle |
|---|---|---|
| `KAPAZITAET` | 2 Boxen je RASS | `ergebnisse/parametertabelle.csv`, Parameter `boxplaetze_RASS1` bis `_RASS3` (MES `tblbuffer`; ⚠ im Labor nicht bestätigt) |
| `BOXPLAETZE` | 8 Positionen je Box | MES `tblboxdef`, Box-Typ 29, `PosCount` |
| `UMLAUFZEIT` | **je Station:** RASS1, RASS2 und RASS3 je 150 s, per `--umlaufzeit STATION=SEKUNDEN` änderbar (z. B. `RASS2=195`; für Modelltest T2 `RASS1=20`) | **⚠ ANNAHME W1** aus `docs/montage-rass2-boxinhalt-wiederkehr.md`: alle drei Stationen liegen auf derselben geschlossenen Schleife, eine Runde ist von jeder aus gleich lang; Spanne 150–195 s (Weg an Station 10 ungeklärt); `ergebnisse/parametertabelle.csv`, Parameter `umlaufzeit_RASS1_bis_RASS3`; soll laut Aufgabenstellung S. 4 aus dem Referenzpaket kommen |
| `BEDARF` RASS2 | 1× 813 (analog PCB), 1× 811 (gyroscope) je Werkstück | MES `tblfinstepparameter` (Parameter 4), siehe `docs/montage-rass2-boxinhalt-wiederkehr.md` |
| `BEDARF` RASS1 | 1× 800 (main PCB), 1× 814 (Display) je Werkstück | Ableitung: Schritte 30 „MAIN PCB“ und 60 „DISPLAY“ (`tblstepdef`) leeren je eine Boxposition; Box 11 für Auftrag 9177 enthält 3× 800 und 3× 814 (`tblboxpos`, Snapshot 15:16). Anders als an RASS2 steht die Teilenummer nicht im Schrittparameter. |
| `BEDARF` RASS3 | 1× 831 (front cover) je Werkstück | Ableitung: Schritt 160 „FRONT COVER“; Box 11 für Auftrag 9180 enthält nur 831 (`tblboxpos`, Snapshot 15:41) |
| `REIHENFOLGE` | RASS1 → RASS2 → RASS3 | MES `tblstepdef`, WPNo 1000 (Schritte 20–70, 90–120, 150–170) |

## 3. Ereignisnamen für Moritz

Die Prüfung übernimmt die Namen, die `src/simulation.py` schreibt. Transport: wie in `main`. Montage: wie im Branch `moritz/simpy-modell-versuchslaeufe` (Szenario `t1`, Stand 07.12.2026); dessen T1-Protokoll besteht die Prüfung ohne Verstöße.

> **Für noch nicht simulierte Ereignisse sind die Namen nur Vorschläge. Andere Namen übernimmt die Prüfung.** Sie stehen zentral oben in `src/pruefung.py`; Umbenennen betrifft nur diese Stelle. Mehrere Angaben im Feld `zustand` werden durch Leerzeichen getrennt (`key=wert key=wert`), weil das Semikolon das Trennzeichen der CSV ist.

| Ereignis | id | ressource | zustand | Status |
|---|---|---|---|---|
| `lieferbereit` | Lieferung | – | `ziel=RASS2 saetze=P1.1,P1.2,P1.3` (Spalte `saetze` in `lieferungen.csv`); optional je Werkstück `inhalt.P1.1=813` für einen unvollständigen Satz (T6a) | vorhanden |
| `zuordnung`, `beladen` | Lieferung | Fahrzeug | – | vorhanden |
| `ankunft_abholort`, `ankunft_ziel` | Lieferung | Fahrzeug | `pos=…` | vorhanden |
| `material_an_station` | Lieferung | Fahrzeug | `station=RASS2` | vorhanden |
| `fahrzeug_frei` | Fahrzeug | Fahrzeug | – | vorhanden |
| `werkstueck_ankunft` | Werkstück | Station | – | im Branch von Moritz |
| `montage_start` | Werkstück | Station | `box=L3` | im Branch von Moritz |
| `komponente_verbraucht` | Werkstück | Station | `box=L3 pno=813` | im Branch von Moritz |
| `montage_ende` | Werkstück | Station | – | im Branch von Moritz |
| `bearbeitung_verpasst` | Werkstück | Station | `grund=material`, `grund=station_belegt` oder `grund=vorgaenger` | Vorschlag |
| `weiterfahrt` | Werkstück | Station | – | Vorschlag |
| `fahrzeug_entzogen`, `fahrzeug_zurueck` | Fahrzeug | Fahrzeug | – | Vorschlag |
| `box_entnommen` | Lieferung | – | `station=RASS2` | vorhanden (T5, M5-Läufe): unmittelbar nach dem letzten `montage_ende` aus der Box (Referenzpaket A06); muss bei gleicher Zeit **nach** diesem `montage_ende` stehen, sonst meldet P5 eine Entnahme während der Montage. Fehlt das Ereignis, gilt die Annahme zu P5 |

Begründung: Die Namen folgen dem Stil der vorhandenen Ereignisse (deutsch, klein, mit Unterstrich) und decken genau ab, was die Aufgabenstellung S. 5 protokolliert haben will („Lieferungen, Werkstückankünfte, Weiterfahrten und Montage in einem Zeitprotokoll“).

## 4. Aufruf

```
python -m src.pruefung --selbsttest                         # 30 Fälle, davon 23 absichtlich fehlerhaft
python -m src.pruefung                                      # prüft ergebnisse/ereignisprotokoll_fifo_konkurrenz.csv
python -m src.pruefung --protokoll <datei> --umlaufzeit RASS2=195  # anderes Protokoll, andere Umlaufzeit
python -m src.pruefung --protokoll <T2-Protokoll> --umlaufzeit RASS1=20  # Modelltest T2 (Wiederkehr nach 20 s)
```

`pruefe(log)` liefert wie bisher die Liste der Verstöße; `pruefe_bericht(log)` zusätzlich die nicht prüfbaren Regeln und die offenen Einheiten.

### Alle Protokolle in einem Durchgang (`src/pruefung_alle.py`, Stand 08.12.2026)

```
python -m src.pruefung_alle                                 # alle ergebnisse/ereignisprotokoll_*.csv
python -m src.pruefung_alle --ordner <ordner> --muster "ereignisprotokoll_*_AP-*.csv" --ausgabe <ordner>
```

Für die Endprüfung, sobald Moritz' Läufe (Modelltests, Basisfall, Stressfälle, Sensitivität) im Ordner `ergebnisse/` liegen. Eigenes Modul statt einer Option in `src/pruefung.py`, damit der Einzelaufruf und der Selbsttest unverändert bleiben. Es nutzt nur `src/pruefung.py` (`pruefe_bericht`, `p5_modus`, `UMLAUFZEIT`), nicht Planer oder Simulation (Aufgabenstellung S. 7: Planung, Simulation und Ergebnisprüfung getrennt aufrufbar). Die Protokolle werden nur gelesen, nicht verändert oder neu erzeugt.

- **Dateinamen:** `ereignisprotokoll_<regel>_<szenario>.csv`, wie `src/simulation.py` sie schreibt (Funktion `main`). Regel = Text bis zum ersten Unterstrich, Szenario = der Rest; das Szenario darf also Unterstriche enthalten (z. B. `stressfall_1`), die Regel nicht. Die Regelnamen in `src/planer.py` (`fifo`, `gesamt`, `produktion`) und die Szenarionamen in `data/testdaten/sensitivitaet/szenarien.csv` (`PW-…`, `AP-…`) lassen sich so eindeutig zerlegen. Passt ein Name nicht (z. B. das Demo-Protokoll `ereignisprotokoll_fifo.csv`), steht das im Bericht; die Datei wird trotzdem geprüft, Regel und Szenario bleiben leer.
- **Sonderparameter:** [`data/pruefung_sonderparameter.csv`](../data/pruefung_sonderparameter.csv), Spalten `muster;parameter;wert;begruendung`. `muster` ist ein Dateimuster (`*` und `?`, Groß-/Kleinschreibung zählt), `parameter` ist `umlaufzeit_<Station>` (Sekunden) oder `kapazitaet` (Boxplätze je Station); eine Begründung mit Fundstelle ist Pflicht. Zeilen, deren `muster` mit `#` beginnt, sind Kommentare. Eine falsche Kopfzeile, ein unbekannter Parameter oder ein ungültiger Wert brechen den Lauf ab (Rückgabewert 2). Ohne Treffer gelten `UMLAUFZEIT` und `KAPAZITAET` aus `src/pruefung.py`. Setzen zwei passende Zeilen denselben Parameter verschieden, wird das Protokoll nicht geprüft und als widersprüchlich gemeldet (kein geratener Vorrang). Eingetragen ist nur T2 (`umlaufzeit_RASS1` = 20 s, Testvorgabe aus `docs/simpy-arbeitsplan.md`, Abschnitt „Projekttests für das SimPy-Modell“). Für die Sensitivitätsszenarien gilt laut `szenarien.csv` (`szenario = alle`, `umlaufzeit_RASS1_bis_RASS3`) dieselbe Umlaufzeit von 150 s wie der Standard; sie brauchen keinen Eintrag.
- **Ausgabe:** `ergebnisse/pruefbericht_alle.csv` (`;`, UTF-8 mit BOM; je Protokoll Datei, Regel, Szenario, Status, Anzahl Ereignisse, Umlaufzeiten, Sonderparameter, P5-Modus, Anzahl und Text der Verstöße, nicht prüfbare Regeln, offene Einheiten; mehrere Einträge in einer Zelle durch ` | ` getrennt) und `ergebnisse/pruefbericht_alle.md` (Übersichtstabelle mit Datum, Commit-Hash und Aufruf; „+ lokale Änderungen“, wenn nicht eingecheckte Dateien beteiligt sind). Beide Dateien werden bei jedem Lauf neu geschrieben, nicht von Hand bearbeiten; sie werden nie selbst als Protokoll gelesen, auch wenn `--muster` auf sie passt. **Reproduzierbarer Stand:** erst Code und Protokolle committen, dann `python -m src.pruefung_alle` laufen lassen und den Bericht in einem eigenen Commit nachschieben. Der Hash im Bericht ist dann der Stand, aus dem er erzeugt wurde; „+ lokale Änderungen“ darf im eingecheckten Bericht nicht stehen.
- **Rückgabewert:** `0`, wenn alle Protokolle ohne Verstöße sind; `1`, wenn mindestens ein Protokoll Verstöße hat, nicht lesbar ist (keine UTF-8-Datei, Spalten `zeit`, `ereignis` oder `id` fehlen oder leer, Zeit keine endliche Zahl, keine Ereignisse), widersprüchliche Sonderparameter hat oder gar kein Protokoll gefunden wird; `2`, wenn die Konfigurationsdatei fehlerhaft ist (dann wird nichts geprüft). Die übrigen Protokolle werden in jedem Fall weiter geprüft.

**Nachweis (Stand 14.12.2026):**
- Selbsttest: 30 Fälle bestanden, davon 7 korrekte Abläufe. Neu: „korrekt (verpasst wegen unvollständigem Satz)“ und „Montage mit unvollständigem Satz“ (P6) für die Satzangabe `inhalt.<Werkstück>`, „Ankunft an anderer Station während Montage“ (P8), „Box entnommen vor Montageende“ (P5, A06). „Vorgänger nicht abgeschlossen“ verschiebt das Montageende an RASS1 auf 420 s und `box_entnommen` für L1 mit (A06), damit der Fall nur den Vorgängerfehler enthält; erwartet **P8** (Ankunft an RASS2 während der Montage an RASS1 und Montage an RASS2 vor Abschluss an RASS1). Die Entnahme während der Montage prüft der eigene Fall „Box entnommen vor Montageende“. Damit löst weiterhin nur „Lieferung an falsche Station“ bewusst zwei Regeln aus.
- Sammelprüfung über alle 39 Protokolle in `main` (Stand nach PR #15): alle ohne Verstöße, auch mit der neuen P5-Bedingung. Gegenprobe P12 an `ereignisprotokoll_fifo_stressfall_2.csv` (nur im Speicher verändert, nicht im Repository hinterlegt): Eine zusätzliche Zuordnung an R24 bei 500 s meldet P12; ein auf 180 s vorgezogener Entzug, während R24 an L3 gebunden ist, meldet P12. Reproduzierbar decken das die Selbsttestfälle „Zuordnung während Entzug“ und „Entzug eines gebundenen Fahrzeugs“ ab; eingebaute Fehler in einem echten M5-Protokoll prüft `python -m src.gegenpruefung_m5 --selbsttest`. Die Gegenprüfung der M5-Läufe steht in [`docs/gegenpruefung-m5.md`](gegenpruefung-m5.md).

**Nachweis (Stand 07.12.2026):**
- Selbsttest: 26 Fälle bestanden („Selbsttest bestanden.“), davon 6 korrekte Abläufe ohne Verstoß (neu: Platz frei nach letztem Satz, Grund `vorgaenger` an RASS1 nicht prüfbar; neuer Fehlerfall: Übergabeplatz überfüllt ohne `box_entnommen`). **Jeder Fall muss genau die erwarteten Regeln auslösen** (nicht nur mindestens). Jede Regel P1–P12 hat mindestens einen eigenen fehlerhaften Fall; nur „Lieferung an falsche Station“ löst bewusst zwei Regeln aus (P11 und P6 als Folgefehler).
- `ereignisprotokoll_fifo_konkurrenz.csv` und `ereignisprotokoll_gesamt_konkurrenz.csv`: keine Verstöße; nicht prüfbar P6–P10 und P12 (keine Montage- und Entzugsereignisse); P5 bedingt prüfbar (weder `box_entnommen` noch `saetze`).
- Branch `moritz/simpy-modell-versuchslaeufe`, Szenarien `t1` und `konkurrenz` (neu erzeugt, mit `saetze`): keine Verstöße; P5 mit der Annahme „Platz frei nach letztem Satz“.
- **Sammelprüfung (08.12.2026):** `python -m src.pruefung_alle` über die fünf Protokolle in `main` (Konkurrenz `fifo`/`gesamt`, T1, T2, T4): alle ohne Verstöße, Rückgabewert 0, Bericht [`ergebnisse/pruefbericht_alle.md`](../ergebnisse/pruefbericht_alle.md). T2 besteht nur mit dem Sonderparameter; ohne ihn meldet P10 die Wiederkehr bei 40 s statt 170 s (Rückgabewert 1). Ein absichtlich fehlerhaftes Protokoll (zweite Zuordnung von L1 an R25, nur in einem temporären Ordner) wird mit P1 und P11 erkannt, Rückgabewert 1; nicht lesbare Dateien, falsche Namen und CRLF-Zeilenenden (so schreibt `src/simulation.py` neue Protokolle; die eingecheckten haben LF) wurden ebenfalls dort getestet.

## 5. Grenzen

- **Montageregeln (P6–P10) sind erst prüfbar,** wenn die Simulation Montageereignisse schreibt.
- **P6, P7 (je Box) und P10 prüfen Satzzuordnungen nur,** wenn `lieferbereit` die Angabe `saetze=…` enthält. Fehlt sie, wird nur geprüft, ob überhaupt eine Box an der Station steht.
- **⚠ ANNAHME zu P5:** Protokolliert die Simulation kein `box_entnommen`, gilt ein Übergabeplatz als frei, sobald alle Sätze der Box verbraucht sind (Montageende des letzten Werkstücks aus `saetze`). Begründung: Die Leerboxrückführung gehört nicht zum Pflichtumfang von Team C (Aufgabenstellung S. 5, Aufzählung der abzubildenden Schritte); die Kapazität der Übergabeplätze muss trotzdem eingehalten werden. Folge: Steht die leere Box in der Anlage länger, prüft P5 zu großzügig. Ein ausdrückliches `box_entnommen` hat Vorrang.
- **P5 nach Referenzpaket A06 (Variante B, ab 13.12.2026):** Bei `box_entnommen` prüft P5 zusätzlich, ob an der Station noch eine Montage aus dieser Box läuft. Geprüft wird nur die laufende Montage, nicht, ob noch unverbrauchte Sätze in der Box sind: Nach A06 wird eine Box erst nach dem letzten `montage_ende` aus ihr entnommen; eine Entnahme mit Restsätzen meldet P5 aber nicht (die Simulation entnimmt erst nach dem letzten Satz). Steht `box_entnommen` zur selben Zeit **vor** dem `montage_ende`, meldet P5 einen Verstoß, weil gleichzeitige Ereignisse in Protokollreihenfolge verarbeitet werden. Die beobachteten 5–6 s bis zur Platzfreigabe (Beobachtung zu den Boxplätzen, unten) bildet das Modell bewusst nicht ab (A06); P5 prüft deshalb nicht, ob die Freigabe zu früh kommt.
- **Grund `vorgaenger` an RASS1:** Der Vorgänger von RASS1 (Auslagern aus dem Lager) steht nicht im Protokoll. P10 meldet diesen Grund dort als nicht prüfbar statt als Fehler.
- **P10 vergleicht die Wiederkehr exakt** mit Weiterfahrt + Umlaufzeit (Modellgrundlage [`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A08). Legt das Team eine andere Regel fest (z. B. abhängig vom Weg oder vom Stau), muss P10 angepasst werden, nicht nur der Wert.
- **Zwischenstationen** (Messen, Kamera) sind nicht modelliert und werden nicht geprüft.
- **Gleichzeitige Ereignisse** werden in Protokollreihenfolge verarbeitet. Getestet: Beide Reihenfolgen aus T3 (`docs/simpy-arbeitsplan.md`) bestehen die Prüfung, wenn sie in sich stimmig protokolliert sind (Material zuerst → Montage; Werkstück zuerst → verpasste Bearbeitung). Die Regel selbst legt die Simulation fest.
- **Festgelegte Anlagenregeln (08.12.2026, mit Moritz abgestimmt, ⚠ ANNAHME; festgelegte Modellgrundlage des Teams in [`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md): (1) A09, (2) A05, (3) seit 13.12.2026 A06 mit `box_entnommen`):** (1) Gleichzeitige Ankunft von Material und Werkstück: zuerst `material_an_station`, dann `werkstueck_ankunft`, die Montage startet sofort. Die Daten geben keinen Beleg: In 383 historischen Montagen startete die Montage frühestens 7 s nach der Boxbuchung an derselben Station (`tblfinstep`, Schritt 215 gegen Montageschritte); eine eigene Ankunftszeit des Werkstücks erfasst das MES nicht. Die Regel passt zur Lesart „zu spät = Ankunft nach dem Bedarf“. (2) Voller Übergabeplatz: Der Robotino wartet mit der Box an der Station und bleibt gebunden (`ankunft_ziel`, später `material_an_station` und `fahrzeug_frei`); P2 meldet eine neue Zuordnung während des Wartens, P5 eine Buchung auf vollen Platz. (3) Ein Platz wird frei unmittelbar nach dem letzten `montage_ende` aus der Box (A06, Variante B, seit 13.12.2026; vorher: sobald der letzte Satz verbraucht ist). Ohne `box_entnommen` gilt die Annahme zu P5.
- **Beobachtung zu den Boxplätzen** (`tblbufferpos`, Snapshots 09.11.2026; je ein Fall pro Station): Die volle Box steht auf Position 2, Position 1 ist während der Nutzung als gebucht markiert (`Booked = 1`, Bedeutung in keiner Unterlage beschrieben). Etwa 5–6 s nach dem letzten Montageende ist Position 2 frei (RASS1 15:24:53 → 15:24:59, RASS2 15:41:39 → 15:41:44, RASS3 15:49:17 → 15:49:22), die leere Box steht danach noch 1,5–8,5 min auf Position 1. Das deutet auf nur eine volle Box je Station hin. Weil es nur drei Fälle aus einem Testlauf sind, rechnet das Modell weiter mit 2 Plätzen (`boxplaetze_*`); die Frage liegt beim Labor (README, „Offene Fragen zu Schnittstellen und Anlagenregeln“).

## 6. Offene Punkte

Was Moritz und Orkun dafür noch erledigen müssen, steht in `README.md`, Abschnitt „Offene Fragen zu Schnittstellen und Anlagenregeln“. Für die Prüfung selbst bleibt offen:

1. **Namen für noch nicht simulierte Ereignisse** (`bearbeitung_verpasst`, `weiterfahrt`, Fahrzeugentzug): übernehmen, sobald die Simulation sie schreibt.
2. ~~**Referenzpaket:** Weiterfahr- und Wiederkehrregel und Montageprioritäten (Aufgabenstellung S. 4–5).~~ Geklärt: Das Referenzpaket sind die MES-Snapshots vom 09.11.2026, ein weiteres Paket kommt nicht; die Regeln sollen zu den Laborbeobachtungen passen (Aussage von Prof. Reusch vom 12.12.2026, mündlich gegenüber einem Mitstudenten, an das Team weitergegeben). Weiterfahr- und Wiederkehrregel und Montageprioritäten sind als Modellgrundlage festgelegt ([`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A08, A09). `UMLAUFZEIT` = 150 s für RASS1 bis RASS3 bleibt ⚠ ANNAHME W1. **Offen:** Weg an Station 10 (150 oder 195 s). Ändert das Team die Regel, muss P10 angepasst werden.
3. ~~**Annahme zu P5** (Abschnitt 5) durch die Übergaberegel der Simulation (T5) ersetzen, sobald sie festgelegt ist.~~ Erledigt 13.12.2026: Die Simulation protokolliert `box_entnommen` nach Referenzpaket A06; die Annahme gilt nur noch für Protokolle ohne dieses Ereignis.
4. **Bedarf an RASS1 und RASS3** ist abgeleitet (Abschnitt 2), weil die Teilenummer dort nicht im Schrittparameter steht.
