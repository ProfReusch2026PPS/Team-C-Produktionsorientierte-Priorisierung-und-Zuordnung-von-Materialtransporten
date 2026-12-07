# Unabhängiges Prüfprogramm (Stand 07.12.2026)

Arbeitspaket A (Viola). Code: [`src/pruefung.py`](../src/pruefung.py). Die Prüfung liest nur das Ereignisprotokoll (Zeit, Ereignis, Identität, Ressource, Zustand) und nutzt weder Planer noch Simulation.

**Geprüfte Quellen, in dieser Reihenfolge:** `README.md`, `docs/`, `ergebnisse/`, `src/` im Repo; Aufgabenstellung `Pruefungsprojekte_IoT_Factory_Studierende.pdf` (Stand 30.10.2026); MES-Snapshots vom 09.11.2026 (lokal).

## 1. Regeln im Überblick

| Regel | Prüft | Stand | Fundstelle |
|---|---|---|---|
| P1 | Jede Lieferung höchstens einmal zugeordnet | bisher | README Zeile 287; Aufgabenstellung S. 7 („Doppelbindungen“) |
| P2 | Kein Fahrzeug gleichzeitig an zwei Lieferungen gebunden | bisher | README Zeile 287; Aufgabenstellung S. 7 |
| P3 | Material an der Station erst nach Zuordnung | bisher | README Zeile 288 |
| P4 | Zuordnung erst nach Lieferbereitschaft | bisher | README Zeile 288 |
| **P5** | Übergabeplätze: höchstens 2 Boxen gleichzeitig je Station; Box nur entnehmen, wenn sie dort steht | **neu** | README Zeile 286; Aufgabenstellung S. 5 („Übergabeplätze haben begrenzte Kapazitäten“); Kapazität: `ergebnisse/parametertabelle.csv` Zeilen 14–16 |
| **P6** | Montage nur mit eigenem, unverbrauchtem Satz in einer Box an der Station; Box für eine bekannte Station und nicht mehr Teile als Plätze | **neu** | README Zeile 284; Aufgabenstellung S. 5 („Montage setzt einen vollständigen Materialsatz in der zulässigen Box voraus“); Satzbindung: `docs/montage-rass2-boxinhalt-wiederkehr.md` |
| **P7** | Mengenbilanz: Verbrauch nur während der eigenen Montage, nur zulässige Teile aus der Montagebox, bei Montageende genau der Bedarf | **neu** | README Zeile 283; Aufgabenstellung S. 5 („Prüfen Sie Mengenbilanz …“) und S. 7 („Mengen“) |
| **P8** | Vorgängerfolge RASS1 → RASS2 → RASS3; Montageende nur nach Montagestart | **neu** | README Zeile 285; Aufgabenstellung S. 7 („Vorgängerbeziehungen“); Reihenfolge: MES `tblstepdef`, WPNo 1000 |
| **P9** | Höchstens eine Montage gleichzeitig je Station | **neu** | README Zeile 286 („Ressourcen…kapazitäten“); Aufgabenstellung S. 7 („Kapazitäten“) |
| **P10** | Montage nur bei Ankunft (kein wartendes Werkstück); verpasste Bearbeitung nur bei Ankunft und nur, wenn Station belegt oder Satz fehlt; danach Weiterfahrt; Wiederkehr nach der Umlaufzeit | **neu** | README Zeile 288; Aufgabenstellung S. 5 („Fehlendes Material darf nicht automatisch ein vor der Station wartendes Werkstück erzeugen“, „Weiterfahr- und Wiederkehrregel“) |
| **P11** | Bindende Transporte: Beladen, Ankunft und Lieferung mit dem zugeordneten Fahrzeug; Lieferung an die Zielstation | **neu** | README Zeile 288; Aufgabenstellung S. 4 („beauftragte Transporte bleiben bindend“) |
| **P12** | Fahrzeugentzug nur im freien Zustand; während des Entzugs keine Zuordnung | **neu** | README Zeile 286 („Verfügbarkeitsgrenzen“); Aufgabenstellung S. 5 („Fahrzeuge werden nur im freien Zustand vorübergehend entzogen“) |

Vor der Erweiterung waren nur P1–P4 abgedeckt (Transportbindung). P11 erweitert P3 und P4, P9 und P12 ergänzen die Doppelbindung P2 um Stationen und Entzug.

Zusätzlich meldet das Programm **offene Einheiten am Laufende** (nicht gelieferte Lieferungen, laufende Montagen, nicht zurückgekehrte Werkstücke, entzogene Fahrzeuge), wie es Aufgabenstellung S. 7 verlangt („Berichten Sie offene Einheiten und deren Zustand“). Das sind Hinweise, keine Fehler.

## 2. Parameter

| Parameter | Wert | Quelle |
|---|---|---|
| `KAPAZITAET` | 2 Boxen je RASS | `ergebnisse/parametertabelle.csv` Zeilen 14–16 (MES `tblbuffer`) |
| `BOXPLAETZE` | 8 Positionen je Box | MES `tblboxdef`, Box-Typ 29, `PosCount` |
| `UMLAUFZEIT` | 150 s, per `--umlaufzeit` einstellbar | **⚠ ANNAHME W1** aus `docs/montage-rass2-boxinhalt-wiederkehr.md`; soll laut Aufgabenstellung S. 4 aus dem Referenzpaket kommen |
| `BEDARF` RASS2 | 1× 813 (analog PCB), 1× 811 (gyroscope) je Werkstück | MES `tblfinstepparameter` (Parameter 4), siehe `docs/montage-rass2-boxinhalt-wiederkehr.md` |
| `BEDARF` RASS1 | 1× 800 (main PCB), 1× 814 (Display) je Werkstück | Ableitung: Schritte 30 „MAIN PCB“ und 60 „DISPLAY“ (`tblstepdef`) leeren je eine Boxposition; Box 11 für Auftrag 9177 enthält 3× 800 und 3× 814 (`tblboxpos`, Snapshot 15:16). Anders als an RASS2 steht die Teilenummer nicht im Schrittparameter. |
| `BEDARF` RASS3 | 1× 831 (front cover) je Werkstück | Ableitung: Schritt 160 „FRONT COVER“; Box 11 für Auftrag 9180 enthält nur 831 (`tblboxpos`, Snapshot 15:41) |
| `REIHENFOLGE` | RASS1 → RASS2 → RASS3 | MES `tblstepdef`, WPNo 1000 (Schritte 20–70, 90–120, 150–170) |

## 3. Ereignisnamen für Moritz

Die Transportereignisse sind so übernommen, wie `src/simulation.py` sie schreibt. Für die Montage gibt es noch keine Ereignisse.

> **⚠ ANNAHME · Vorschläge für die Montageereignisse, mit Moritz abzustimmen.** Sie stehen zentral oben in `src/pruefung.py`; Umbenennen betrifft nur diese Stelle. Mehrere Angaben im Feld `zustand` werden durch Leerzeichen getrennt (`key=wert key=wert`), weil das Semikolon das Trennzeichen der CSV ist.

| Ereignis | id | ressource | zustand | Status |
|---|---|---|---|---|
| `lieferbereit` | Lieferung | – | `ziel=RASS2` **neu, optional:** `saetze=P1.1,P1.2,P1.3` | vorhanden, Erweiterung vorgeschlagen |
| `zuordnung`, `beladen`, `ankunft_ziel` | Lieferung | Fahrzeug | – | vorhanden |
| `material_an_station` | Lieferung | Fahrzeug | `station=RASS2` | vorhanden |
| `fahrzeug_frei` | Fahrzeug | Fahrzeug | – | vorhanden |
| `box_entnommen` | Lieferung | – | `station=RASS2` | Vorschlag (Leerbox verlässt den Übergabeplatz) |
| `werkstueck_ankunft` | Werkstück | Station | – | Vorschlag |
| `bearbeitung_verpasst` | Werkstück | Station | `grund=material` oder `grund=station_belegt` | Vorschlag |
| `weiterfahrt` | Werkstück | Station | – | Vorschlag |
| `montage_start` | Werkstück | Station | `box=L3` | Vorschlag |
| `komponente_verbraucht` | Werkstück | Station | `box=L3 pno=813` | Vorschlag |
| `montage_ende` | Werkstück | Station | – | Vorschlag |
| `fahrzeug_entzogen`, `fahrzeug_zurueck` | Fahrzeug | Fahrzeug | – | Vorschlag |

Begründung: Die Namen folgen dem Stil der vorhandenen Ereignisse (deutsch, klein, mit Unterstrich) und decken genau ab, was die Aufgabenstellung S. 5 protokolliert haben will („Lieferungen, Werkstückankünfte, Weiterfahrten und Montage in einem Zeitprotokoll“).

## 4. Aufruf

```
python -m src.pruefung --selbsttest                         # 17 Fälle, davon 15 absichtlich fehlerhaft
python -m src.pruefung                                      # prüft ergebnisse/ereignisprotokoll_fifo_konkurrenz.csv
python -m src.pruefung --protokoll <datei> --umlaufzeit 130 # anderes Protokoll, andere Umlaufzeit
```

`pruefe(log)` liefert wie bisher die Liste der Verstöße; `pruefe_bericht(log)` zusätzlich die nicht prüfbaren Regeln und die offenen Einheiten.

**Nachweis (Stand dieses Pull Requests):**
- Selbsttest: alle 17 Fälle richtig erkannt („Selbsttest bestanden.“). Jede neue Regel P5–P12 wird von mindestens einem fehlerhaften Fall ausgelöst.
- `ereignisprotokoll_fifo_konkurrenz.csv` und `ereignisprotokoll_gesamt_konkurrenz.csv`: keine Verstöße; nicht prüfbar P6–P10 und P12 (keine Montage- und Entzugsereignisse).

## 5. Grenzen

- **Montageregeln (P6–P10) sind erst prüfbar,** wenn die Simulation Montageereignisse schreibt.
- **P6 und P10 prüfen Satzzuordnungen nur,** wenn `lieferbereit` die Angabe `saetze=…` enthält. Fehlt sie, wird nur geprüft, ob überhaupt eine Box an der Station steht.
- **P10 vergleicht die Wiederkehr exakt** mit Weiterfahrt + Umlaufzeit. Kommt das Referenzpaket mit einer anderen Regel (z. B. abhängig vom Weg oder vom Stau), muss P10 angepasst werden, nicht nur der Wert.
- **Zwischenstationen** (Messen, Kamera) sind nicht modelliert und werden nicht geprüft.
- **Gleichzeitige Ereignisse** werden in Protokollreihenfolge verarbeitet. Die Regel für gleichzeitige Ereignisse (T3 in `docs/simpy-arbeitsplan.md`) ist noch nicht festgelegt.

## 6. Offene Punkte

1. **Ereignisnamen** (Abschnitt 3) mit Moritz abstimmen; danach die Montage in `src/simulation.py` mit diesen Namen protokollieren.
2. **Satzangabe in `lieferbereit`** (`saetze=…`): Moritz soll sie mitschreiben, damit P6 und P10 vollständig prüfen.
3. **Referenzpaket:** Weiterfahr- und Wiederkehrregel und Montageprioritäten (Aufgabenstellung S. 4–5). Bis dahin gilt `UMLAUFZEIT` = 150 s (W1).
4. **Bedarf an RASS1 und RASS3** ist abgeleitet (Abschnitt 2), weil die Teilenummer dort nicht im Schrittparameter steht.
5. **Regel für gleichzeitige Ereignisse** (T3) festlegen und in P10 berücksichtigen.
