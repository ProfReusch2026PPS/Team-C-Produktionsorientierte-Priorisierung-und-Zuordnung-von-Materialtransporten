# Datenwörterbuch (Arbeitspaket A, Stand 09.12.2026)

Verlangt in der README, Abschnitt „3. Nach dem Besuch: Daten und Modellgrenze festlegen“: Objekt, Feld, Bedeutung, Einheit, Schlüssel, Zeitbezug und Quelle. Das Wörterbuch enthält **nur die MES-Tabellen und Felder, die das Projekt tatsächlich nutzt** (Befundregister, Parametertabelle, `src/datenqualitaet_snapshots.py`, `src/parameter.py`, `src/testdatensatz.py`, Belegstellen in `docs/`), dazu die Spalten der eigenen Dateien, damit die Schnittstellen zwischen Planer, Simulation und Prüfung beschrieben sind.

**Lesehilfe**

- **Objekt** ist die Tabelle bzw. Datei in der Abschnittsüberschrift, darunter steht je Feld eine Zeile.
- **Bedeutung** wird aus der MES-Dokumentation übernommen, mit Fundstelle. Steht dort nichts, heißt es **„nicht dokumentiert“**. Wo das Projekt eine Bedeutung abgeleitet hat, ist das als **⚠ ANNAHME** gekennzeichnet und auf den Befund verwiesen. Lücken bleiben sichtbar und werden nicht gefüllt.
- **Schlüssel:** PK = Primärschlüssel laut Tabellendefinition im Snapshot; „→“ = Verweis auf ein Feld einer anderen Tabelle, so wie das Projekt verknüpft.
- **Zeitbezug:**
  - *geplant*: Planwert des MES;
  - *gebucht*: Zeitpunkt, den das MES bei einem Ereignis einträgt („Sobald die Ausführung beginnt …“, MES.md, „Current Orders“);
  - *Momentaufnahme*: Zustand zum Zeitpunkt des Snapshots, Änderungen werden nicht gespeichert (Snapshot-Readme);
  - *Stammdaten*: zeitunabhängige Konfiguration;
  - *Modellzeit*: Sekunden ab dem Nullpunkt des Datensatzes bzw. der Simulation.
  
  Ein gemessener Wert im engeren Sinn (Sensor, Stoppuhr) kommt unter den genutzten Feldern nicht vor.
- **Quelle:** woher die Werte stammen und wo das Projekt sie nutzt.

**Abkürzungen der Fundstellen** (Kursunterlagen liegen nicht im Repository)

| Kürzel | Unterlage |
|---|---|
| DI | `Datenbank Inhalte.xlsx` (Kursordner „Studenten Reusch-2/Weitere Materialien“), Blatt in Klammern |
| MES.md | `MES.md` (Kursordner „Studenten Reusch-2/markdown original“), Abschnitt in Klammern |
| HB | `EN_MES4_Manual.pdf`, Abschnitt 1.3.3 „Resources window“ |
| Schema | Tabellendefinition (`CREATE TABLE`) im Snapshot vom 09.11.2026, 15:57 Uhr: Datentyp und Primärschlüssel |
| Snapshot-Readme | `Readme.md` im Ordner der MES-Snapshots, Abschnitt „Was sich daraus ableiten lässt“ |
| BR | `ergebnisse/befundregister_snapshots_2026-11-09.csv`, Zeile mit der genannten Prüfregel |
| PT | `ergebnisse/parametertabelle.csv`, genannter Parameter |
| MB | `docs/montage-rass2-boxinhalt-wiederkehr.md`, genannter Abschnitt oder Auszug (A1–A10) |

Zeitpunkte im MES sind `datetime` ohne Zeitzone (Schema); welche Zeitzone gilt, ist nicht dokumentiert. Die Snapshots wurden am 09.11.2026 zwischen 15:16 und 15:57 Uhr gezogen; die `tblfin*`-Tabellen im letzten Snapshot enthalten alle abgeschlossenen Durchläufe 06/2025–11/2026 (`docs/parameter-und-testdaten.md`, Einleitung).

## 1. MES: Auftrags- und Arbeitsschrittdaten

Laut DI (Auftragsdaten) werden Aufträge über Auftragsnummer (`ONo`) und Position (`OPos`) identifiziert und nach Fertigstellung aus `tblOrder`, `tblOrderPos`, `tblStep` und `tblStepParameter` in die `tblFin*`-Tabellen kopiert. Das Projekt wertet deshalb die `tblfin*`-Tabellen aus.

### tblfinstep – abgeschlossene Arbeitsschritte

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| StepNo | Nummer des Schrittes (DI, Arbeitspläne) | – | PK (StepNo, ONo, OPos) | – | letzter Snapshot; Testdaten (Schritt vor bzw. an der RASS, `src/testdatensatz.py`), BR „Schlüssel (ONo, OPos, StepNo) doppelt“ |
| ONo | Auftragsnummer (DI, Arbeitspläne) | – | PK; → tblfinorder.ONo | – | letzter Snapshot; Verknüpfung Lieferung → Auftrag |
| OPos | Auftragsposition (DI, Arbeitspläne) | – | PK; → tblfinorderpos (ONo, OPos) | – | letzter Snapshot; BR „Schritt ohne zugehörige Auftragsposition“ |
| WPNo | Nummer des Arbeitsplans (DI, Arbeitspläne) | – | → tblstepdef.WPNo | – | letzter Snapshot; Montagedauern nur für WPNo 1000 (`docs/parameter-und-testdaten.md`, „Entscheidungen“) |
| Description | Beschreibung des Schrittes (DI, Arbeitspläne) | – | – | – | letzter Snapshot; zum Lesen der Operationen, z. B. „store box to target“ |
| OpNo | Nummer der Operation, die durchgeführt wird (DI, Arbeitspläne) | – | → tblresourceoperation.OpNo | – | letzter Snapshot; genutzt: 220 „prepare a box for comming orders“ (Box fertig), 215 „store box to target“ (Box an Station gebucht), Montageoperationen an den RASS (Liste in `src/datenqualitaet_snapshots.py`); Texte aus `Description` |
| PlannedStart | geplante Startzeit (DI, Arbeitspläne) | Zeitpunkt | – | geplant | letzter Snapshot; nicht für Dauern verwendet, BR „Plandauer (PlannedEnd - PlannedStart) = 0 s“ |
| PlannedEnd | geplante Endzeit (DI, Arbeitspläne) | Zeitpunkt | – | geplant | wie PlannedStart |
| Start | tatsächliche Startzeit (DI, Arbeitspläne); wird bei Beginn der Ausführung eingetragen (MES.md, „Current Orders“) | Zeitpunkt | – | gebucht | letzter Snapshot; Grundlage aller Ist-Dauern (PT `montagedauer_*`, `fahrzeit_*`, Testdaten); BR „Start oder End fehlt“, „End vor Start“, „Dauer > 1 h“ |
| End | tatsächliche Endzeit (DI, Arbeitspläne) | Zeitpunkt | – | gebucht | wie Start |
| ResourceID | Ressource, für die der Schritt geplant ist (DI, Arbeitspläne) | – | → tblresource.ResourceID | – | letzter Snapshot; RASS1/2/3 = 2/4/6 (`src/parameter.py`). ⚠ In Transportschritten steht die Zielstation, nicht der Robotino: BR „Robotino in Transportschritten nicht erfasst (ResourceID = Zielstation)“; außerdem BR „ResourceID = 0“ |
| TransportTime | Transportzeit in Sekunden (DI, Arbeitspläne) | s | – | nicht dokumentiert | letzter Snapshot. ⚠ Überall 0, also nicht gepflegt (BR „TransportTime = 0“). Fahrzeiten sind deshalb eine Szenarioannahme (PT `fahrzeit_*`) |

### tblfinorder – abgeschlossene Aufträge

Enthält Produktions- und Kommissionieraufträge (Testlauf: Produktion 9176, 9178; Kommissionierung 9177, 9179, 9180; `src/testdatensatz.py`).

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| ONo | Auftragsnummer (DI, Auftragsdaten) | – | PK | – | letzter Snapshot; BR „Schlüssel (ONo) doppelt“ |
| PlannedStart | geplanter Start (DI, Auftragsdaten); wird beim Anlegen eines Auftrags in der Maske festgelegt (MES.md, „New Customer/Production Order“) | Zeitpunkt | – | geplant | letzter Snapshot. ⚠ ANNAHME: bei Kommissionieraufträgen als Anlagezeitpunkt gelesen (`docs/parameter-und-testdaten.md`, „Entscheidungen“, Kommissionierzeit; PT `anlage_bis_box_bereit`; Spalte `kommissionierauftrag_angelegt` der Testdaten). Für automatisch erzeugte Kommissionieraufträge ist diese Lesart nicht dokumentiert |
| State | Status des gesamten Auftrags (DI, Auftragsdaten); Werte siehe tblstates | – | → tblstates.State | Momentaufnahme des Abschlusses | letzter Snapshot; BR „Status 100 (finished), aber kein End-Zeitpunkt“ |
| End | tatsächliches Ende (DI, Auftragsdaten) | Zeitpunkt | – | gebucht | letzter Snapshot; nur Vollständigkeitsprüfung (BR, wie State) |

### tblfinorderpos – abgeschlossene Auftragspositionen

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| ONo | Auftragsnummer (DI, Auftragsdaten) | – | PK (ONo, OPos); → tblfinorder.ONo | – | letzter Snapshot; BR „Position ohne zugehörigen Auftrag“ |
| OPos | Auftragsposition (DI, Auftragsdaten) | – | PK | – | letzter Snapshot; Werkstück = ONo.OPos (z. B. 9176.1) |
| WPNo | Nummer des Arbeitsplans (DI, Auftragsdaten) | – | → tblstepdef.WPNo | – | letzter Snapshot |
| State | Status (DI, Auftragsdaten); für `tblOrderPos`: 0 = noch nicht gestartet, 1 = wartend, 10 = wird bearbeitet, 99 = Fehler, 100 = fertig (DI, Auftragsdaten) | – | → tblstates.State | Momentaufnahme des Abschlusses | letzter Snapshot; State 99 als Abbruch gewertet (BR „abgeschlossene Position mit Status ungleich 100“; `src/parameter.py`) |
| End | tatsächliches Ende (DI, Auftragsdaten) | Zeitpunkt | – | gebucht | letzter Snapshot; BR „Status 100 (finished), aber kein End-Zeitpunkt“ |

### tblfinstepparameter – Parameter der abgeschlossenen Schritte

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| StepNo, ONo, OPos | Schritt, Auftrag, Position (DI, Arbeitspläne) | – | PK (StepNo, ONo, OPos, ParameterNo); → tblfinstep | – | letzter Snapshot |
| WPNo | Arbeitsplannummer (DI, Arbeitspläne) | – | → tblstepdef.WPNo | – | letzter Snapshot; Filter WPNo 1000 |
| ParameterNo | Parameternummer (DI, Arbeitspläne). Was die einzelnen Nummern bedeuten, ist nicht dokumentiert | – | PK | – | letzter Snapshot. ⚠ ANNAHME: Parameter 2 = Boxposition, Parameter 4 = Teilenummer (PNo); abgeleitet aus `SqlWrite` und dem Abgleich mit `tblboxpos` (MB, A5 und A6) |
| Parameter | Parameter (Wert) (DI, Arbeitspläne) | – | – | – | letzter Snapshot; Satzzuordnung `saetze` und `ergebnisse/verknuepfung_lieferungen_2026-11-09.csv`. ⚠ An RASS1 und RASS3 steht keine Teilenummer im Parameter (BR „Verknüpfung Lieferung -> Werkstück -> Boxposition …“) |

### tblstepdef – Arbeitsplan-Schritte (Stammdaten)

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| WPNo | Arbeitsplannummer (DI, Arbeitspläne) | – | PK (WPNo, StepNo) | Stammdaten | letzter Snapshot |
| StepNo | Schrittnummer (DI, Arbeitspläne) | – | PK | Stammdaten | letzter Snapshot; Vorgängerfolge RASS1 → RASS2 → RASS3 (`docs/pruefprogramm.md`, „1. Regeln im Überblick“, P8) |
| Description | Beschreibung (DI, Arbeitspläne) | – | – | Stammdaten | letzter Snapshot; MB, A6 |
| OpNo | Operationsnummer (DI, Arbeitspläne) | – | – | Stammdaten | letzter Snapshot |
| ResourceID | Ressource, für die der Schritt geplant ist (DI, Arbeitspläne) | – | → tblresource.ResourceID | Stammdaten | letzter Snapshot |
| TransportTime | Transportzeit in Sekunden (DI, Arbeitspläne) | s | – | Stammdaten | letzter Snapshot. ⚠ Überall 0 (BR „TransportTime = 0“, Tabelle tblstepdef) |
| SqlWrite | nicht dokumentiert (DI, Arbeitspläne: Feld ohne Beschreibung) | – | – | Stammdaten | letzter Snapshot. ⚠ ANNAHME: SQL-Anweisung, die das MES im Schritt ausführt; `tblBoxPos.PNo = 0` wird als Leeren der verbrauchten Boxposition gelesen (MB, „2. Boxinhalt und Verbrauch“ und A6) |

### tblresourceoperation – Operationen je Ressource (Stammdaten)

In DI als `tblressourceoperation` geführt (Blatt Ressourcen). Laut MES.md („Ressources“) haben Robotinos keine Operationen.

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| ResourceID | Nummer der Ressource (DI, Ressourcen) | – | PK (ResourceID, OpNo); → tblresource | Stammdaten | letzter Snapshot |
| OpNo | Nummer der zugeordneten Operation (DI, Ressourcen) | – | PK | Stammdaten | letzter Snapshot |
| WorkingTime | Arbeitszeit in Sekunden (DI, Ressourcen) | s | – | Stammdaten (im Projekt als Soll-Zeit gelesen) | letzter Snapshot; BR „Ist-Median mehr als 3-mal so hoch wie Soll-Bearbeitungszeit“: Ist-Zeiten aus tblfinstep werden verwendet |

### tblstates – Statuswerte (Stammdaten)

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| State | Statuswert 0, 1, 10, 15, 99, 100 (DI, Arbeitspläne) | – | PK | Stammdaten | letzter Snapshot |
| Description | 0 = not started yet, 1 = started and pending, 10 = working, 15 = moving, 99 = Error, 100 = finished (DI, Arbeitspläne) | – | – | Stammdaten | letzter Snapshot; BR (State 99 = Error); MB, A9 |

## 2. MES: Ressourcen, Robotinos und Topologie

### tblresource – Ressourcen (Stammdaten)

In DI als `tblressource` geführt (Blatt Ressourcen). Laut MES.md („Ressources“) sind Ressourcen die Module und Robotinos; die `ResourceID` steckt auch in der IP-Adresse.

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| ResourceID | Nummer der Ressource (DI, Ressourcen) | – | PK | Stammdaten | letzter Snapshot; BR „ResourceID nicht in den Stammdaten“; RASS1/2/3 = 2/4/6, Robotinos 20–25 |
| Description | kurze Beschreibung (DI, Ressourcen) | – | – | Stammdaten | letzter Snapshot; Robotinos werden über „Robotino“ in der Beschreibung erkannt (PT `robotinos_registriert`, `src/parameter.py`) |
| TopologyType | Art der Station (Weiche, Gerade, …) (DI, Ressourcen) | – | → tbltopologytype.ID | Stammdaten | letzter Snapshot; Station 10 (MB, A7) |

### tblmachinereport – Statusmeldungen der Ressourcen

In DI ohne Beschreibung (Blatt „Namen aller Tabellen“: Bereich „??“). Laut MES.md („Ressources“ unter „Bestandsmanagement / Production Control“) ist die Ansicht „Resources“ fast eine 1:1-Ausgabe dieser Tabelle.

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| ResourceID | Ressource der Meldung; nicht dokumentiert, Name wie in tblresource | – | PK (ResourceID, TimeStamp, ID); → tblresource | – | letzter Snapshot; Robotinos 20–25 |
| TimeStamp | nicht dokumentiert | Zeitpunkt | PK | ⚠ ANNAHME: gebucht (Zeitpunkt der Statusmeldung) | letzter Snapshot; BR „Robotino ohne Meldung am 09.11. nach 11:33“; PT `robotinos_aktiv` |
| Busy | Ressource ist beschäftigt (HB: „Busy: Yellow if the resource is busy“; MES.md: ob die Maschine aktuell eine Operation ausführt) | 0/1 | – | wie TimeStamp | letzter Snapshot; BR „Robotino-Busy-Intervall > 1 h“. Welcher Robotino welche Box gefahren hat, lässt sich daraus nicht ablesen (`docs/parameter-und-testdaten.md`, „Nicht abgedeckt“) |
| ID | nicht dokumentiert (Schema: fortlaufende Nummer, `AUTO_INCREMENT`) | – | PK | – | letzter Snapshot; nur zum Sortieren gleichzeitiger Meldungen |

### tblagvdocked – Robotino an Ressource

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| AgvId | Nummer des Robotinos (DI, Robotino) | – | PK | Momentaufnahme | Snapshots |
| ResourceId | Nummer der Ressource (DI, Robotino). Was „angedockt“ im Betrieb bedeutet, ist nicht dokumentiert | – | → tblresource | Momentaufnahme | Snapshots. ⚠ Überall 0, keine Zuordnung (`docs/parameter-und-testdaten.md`, „Entscheidungen“, Lade- und Parkregeln) |

### tbltopology – Verbindungen zwischen Stationen (Stammdaten)

DI führt die Felder ohne Beschreibung (Blatt Arbeitspläne).

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| SourceId | nicht dokumentiert | – | PK (SourceId, SourcePositionId, ShuntId); → tblresource | Stammdaten | letzter Snapshot. ⚠ ANNAHME: Station, von der ein Bandabschnitt ausgeht (MB, „1. Rückkehr bei Materialmangel“ und A7) |
| SourcePositionId | nicht dokumentiert | – | PK | Stammdaten | ⚠ ANNAHME: Band bzw. Position an der Ausgangsstation (MB, A7) |
| ShuntId | nicht dokumentiert | – | PK | Stammdaten | im Projekt nicht ausgewertet |
| TargetId | nicht dokumentiert | – | → tblresource | Stammdaten | ⚠ ANNAHME: Zielstation des Abschnitts; geschlossene Schleife 2 → 3 → … → 13 → 2 (PT `umlaufzeit_RASS1_bis_RASS3`) |
| TargetPositionId | nicht dokumentiert | – | – | Stammdaten | ⚠ ANNAHME: Band an der Zielstation, z. B. Band 2 an Station 10 (MB, A7, Lesart W2b) |

### tbltopologytype – Stationstypen (Stammdaten)

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| ID | nicht dokumentiert (DI, Arbeitspläne: Feld ohne Beschreibung) | – | PK | Stammdaten | letzter Snapshot |
| TopologyName | nicht dokumentiert; Inhalt z. B. „(1 P; 1 Out) + (1 P; 2 Out)“ für Typ 3 | – | – | Stammdaten | MB, A7 (Station 10) |

## 3. MES: Boxen, Puffer und Werkstückträger

Laut DI (Behälter) enthalten diese Tabellen Informationen zu den Boxen im Hochregallager, den Carriern in der Anlage und den Paletten. Belegungen in `tblbufferpos` und ähnlichen Tabellen werden nicht historisiert (Snapshot-Readme). Deshalb sind sie nur als Momentaufnahme vorhanden.

### tblboxpos – Positionen in einer Box

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| BoxPos | Box-Position (DI, Behälter) | – | PK (BoxPos, BoxPNo, BoxId) | Momentaufnahme | alle 6 Snapshots; MB, A1 und A2 |
| BoxPNo | Boxteilenummer (DI, Behälter) | – | PK; → tblboxdef.BoxPNo | Momentaufnahme | alle 6 Snapshots |
| BoxId | Box-Identifikation (DI, Behälter) | – | PK | Momentaufnahme | alle 6 Snapshots; Box 18 (BR „Stichprobe (manuell)“) |
| ONo | Auftragsnummer (DI, Behälter) | – | → tblorder/tblfinorder.ONo | Momentaufnahme | alle 6 Snapshots; Reservierung je Werkstück (BR „Reservierung (ONo ungleich 0) ohne zuordenbaren Auftrag“) |
| OPos | Auftragsposition (DI, Behälter) | – | mit ONo → Werkstück | Momentaufnahme | alle 6 Snapshots |
| PNo | Teilenummer (DI, Behälter) | – | → tblparts.PNo | Momentaufnahme | alle 6 Snapshots. ⚠ ANNAHME: PNo = 0 bedeutet leere Position (aus `SqlWrite`, MB, A6) |

### tblboxdef – Boxtypen (Stammdaten)

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| BoxPNo | Boxteilenummer (DI, Behälter) | – | PK | Stammdaten | letzter Snapshot |
| PosCount | „Anzahl der Positionen?“ (DI, Behälter: mit Fragezeichen, also auch dort unsicher) | Positionen | – | Stammdaten | BR „Box mit mehr belegten Positionen als PosCount“ |

### tblbuffer – Puffer je Ressource (Stammdaten)

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| ResourceId | Nummer der Ressource (DI, Buffer) | – | PK (ResourceId, BufNo); → tblresource | Stammdaten | letzter Snapshot |
| BufNo | Nummer des Buffers (DI, Buffer) | – | PK | Stammdaten | letzter Snapshot |
| Description | Beschreibung (optional) (DI, Buffer) | – | – | Stammdaten | Puffer „Box“ an RASS1/2/3 (PT `boxplaetze_*`) |
| Rows | nicht dokumentiert (DI, Buffer) | – | – | Stammdaten | ⚠ ANNAHME: Rows × Columns = Zahl der Boxplätze (PT `boxplaetze_RASS1` bis `_RASS3`: 1 × 2) |
| Columns | nicht dokumentiert (DI, Buffer) | – | – | Stammdaten | wie Rows |

### tblbufferpos – Belegung der Pufferplätze

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| ResourceId | Nummer der Ressource (DI, Buffer) | – | PK (ResourceId, BufNo, BufPos) | Momentaufnahme | alle 6 Snapshots |
| BufNo | Nummer des Buffers (DI, Buffer) | – | PK; → tblbuffer | Momentaufnahme | alle 6 Snapshots |
| BufPos | Position des Buffers (DI, Buffer) | – | PK | Momentaufnahme | alle 6 Snapshots; Position 1 und 2 an den RASS (`docs/pruefprogramm.md`, „5. Grenzen“, Beobachtung zu den Boxplätzen) |
| BoxID | Box-Identifizierung (DI, Buffer) | – | → tblboxpos.BoxId | Momentaufnahme | alle 6 Snapshots; BR „Box auf mehreren Pufferplätzen gleichzeitig“; MB, A3 |
| Quantity | Menge (DI, Buffer) | nicht dokumentiert | – | Momentaufnahme | BR „Menge negativ oder über QuantityMax“ |
| QuantityMax | Maximal-Menge (DI, Buffer) | nicht dokumentiert | – | Momentaufnahme | wie Quantity |
| Booked | nicht dokumentiert (DI, Buffer: Feld ohne Beschreibung) | 0/1 | – | Momentaufnahme | ⚠ Beobachtung: Position 1 ist während der Nutzung mit `Booked = 1` markiert; Bedeutung in keiner Unterlage beschrieben (`docs/pruefprogramm.md`, „5. Grenzen“, Beobachtung zu den Boxplätzen) |

### tblcarrier – Werkstückträger

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| CarrierID | Carrier-Identifikation (DI, Behälter) | – | PK | Momentaufnahme | Snapshots; MB, A8 |
| ONo, OPos | Auftragsnummer, Auftragsposition (DI, Behälter) | – | → Werkstück | Momentaufnahme | MB, A8 |
| LastResource | letzte genutzte Ressource (DI, Behälter) | – | → tblresource | Momentaufnahme | ⚠ In allen Snapshots 0: Das Feld ist vorgesehen, wird aber nicht gefüllt. Werkstückbewegungen sind deshalb nicht protokolliert (`docs/datenqualitaet.md`, „4. Grenzen“; MB, „1. Rückkehr bei Materialmangel“ und A8) |
| LastPosition | letzte genutzte Position (DI, Behälter) | – | – | Momentaufnahme | ⚠ wie LastResource, überall 0 (MB, A8) |

### tblparts – Teile (Stammdaten)

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| PNo | Teilenummer (DI, Produkte) | – | PK | Stammdaten | letzter Snapshot; MB, A4 (z. B. 811, 813) |
| Description | Beschreibung (DI, Produkte) | – | – | Stammdaten | MB, „2. Boxinhalt und Verbrauch“ |

### tblorder, tblorderpos – laufende Aufträge

| Objekt.Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| tblorder.ONo | Auftragsnummer (DI, Auftragsdaten) | – | PK | Momentaufnahme | alle 6 Snapshots; nur für den Abgleich der Box-Reservierungen (BR „Reservierung (ONo ungleich 0) ohne zuordenbaren Auftrag“) |
| tblorderpos.ONo, OPos | Auftragsnummer, -position (DI, Auftragsdaten) | – | PK (ONo, OPos) | Momentaufnahme | MB, A9 |
| tblorderpos.State | aktueller Status (0 = noch nicht gestartet, 1 = wartend, 10 = wird bearbeitet, 99 = Fehler, 100 = fertig) (DI, Auftragsdaten) | – | → tblstates | Momentaufnahme | MB, A9 (State 1 während der Produktion) |

## 4. Eigene Dateien: Testdaten

Erzeugt mit `python -m src.testdatensatz` (`docs/parameter-und-testdaten.md`, „Dateien“). Alle Dateien: UTF-8 mit BOM, Trennzeichen `;`.

**Nullpunkt der Modellzeit:**
- **Testlauf:** Freigabe des ersten Werkstücks am 09.11.2026 um 15:07:48 Uhr (`src/testdatensatz.py`, Kopf).
- **Konkurrenzfall:** Simulationsbeginn.

### lieferungen.csv – Boxlieferungen (Eingabe für Planer und Simulation)

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| id | Lieferung, z. B. `L9177` (Testlauf) oder `L1` (Konkurrenzfall) | – | PK | – | Testlauf: „L“ + Kommissionierauftrag; Konkurrenzfall: gesetzt |
| kommissionierauftrag | Kommissionierauftrag der Box (nur Testlauf) | – | → tblfinorder.ONo | – | tblfinstep |
| produktionsauftrag | Produktionsauftrag, dem die Box zugeordnet ist (nur Konkurrenzfall) | – | – | – | ⚠ Szenarioannahme (`docs/parameter-und-testdaten.md`, „Entscheidungen“, Satzzuordnung) |
| bereit | Zeitpunkt, ab dem die Lieferung abholbereit ist | s | – | Modellzeit | Testlauf: letztes Ende von OpNo 220 (tblfinstep, gebucht); Konkurrenzfall: Szenarioannahme |
| abholort | Abholort der Box, immer `PICKSORT` | – | → fahrzeiten.von | – | gesetzt |
| ziel | Zielstation `RASS1`–`RASS3` | – | → fahrzeiten.nach | – | Testlauf: Kommissionierauftrag → Station (`src/testdatensatz.py`) |
| positionen | Anzahl kommissionierter Positionen | Positionen | – | – | Testlauf: Anzahl Schritte OpNo 220 |
| saetze | Werkstücke, für die die Box je einen vollständigen Materialsatz trägt (ONo.OPos, durch Komma getrennt) | – | → werkstueckbedarf.werkstueck | – | Testlauf: tblfinstepparameter, Parameter 2 (⚠ ANNAHME, siehe dort); Konkurrenzfall: Szenarioannahme |
| zweck | Beschreibung der Lieferung (nur Konkurrenzfall) | – | – | – | gesetzt |
| kommissionierauftrag_angelegt | Anlagezeitpunkt des Kommissionierauftrags, negativ = vor dem Nullpunkt (nur Testlauf) | s | – | Modellzeit aus einem Planwert | tblfinorder.PlannedStart, ⚠ ANNAHME (siehe dort) |
| quelle | Herkunft der Werte | – | – | – | – |

### werkstueckbedarf.csv – Materialbedarf je Werkstück und Station

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| werkstueck | Werkstück als ONo.OPos (Testlauf) bzw. P1.1 … (Konkurrenzfall) | – | PK (werkstueck, station) | – | tblfinorderpos |
| station | Station `RASS1`–`RASS3` | – | PK | – | – |
| bedarf_ab | frühester Zeitpunkt, ab dem das Werkstück an der Station Material braucht | s | – | Modellzeit | Testlauf: Ende des Schritts direkt vor der Station (tblfinstep, StepNo 10/80/140); Konkurrenzfall: Szenarioannahme |
| montage_dauer | Dauer der Montage an der Station | s | – | – | Testlauf: Ist-Werte aus tblfinstep; Konkurrenzfall: Median aus PT |
| ist_montage_start, ist_montage_ende | tatsächlicher Montagebeginn und -abschluss (nur Testlauf) | s | – | Modellzeit aus gebuchten Zeiten | tblfinstep, erster bzw. letzter Schritt an der Station |
| warten_bis_start | ist_montage_start − bedarf_ab (nur Testlauf) | s | – | – | berechnet. ⚠ Materialwartezeit nicht direkt messbar (BR „Materialwartezeit nicht direkt messbar“) |
| quelle | Herkunft der Werte | – | – | – | – |

### fahrzeuge.csv, fahrzeiten.csv, ist_referenz.csv

| Objekt.Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| fahrzeuge.id | Fahrzeug im Modell, z. B. `R24` | – | PK | – | gesetzt |
| fahrzeuge.resource_id | ResourceID des Robotinos | – | → tblresource.ResourceID | – | tblmachinereport: nur 24 und 25 mit Meldungen am 09.11. (PT `robotinos_aktiv`, ⚠ ANNAHME) |
| fahrzeuge.start | Startposition | – | → fahrzeiten.von/nach | Modellzeit 0 | ⚠ Annahme, nicht protokolliert (BR „Startposition der Robotinos nicht protokolliert“) |
| fahrzeiten.von, nach | Start- und Zielort einer Fahrt | – | PK (von, nach) | – | gesetzt |
| fahrzeiten.sekunden | Fahrzeit, symmetrisch auch als Leerfahrt | s | – | – | ⚠ Szenarioannahme: Median „Box fertig → Box an Station gebucht“ (PT `fahrzeit_*`; BR „Fahrzeit PICKSORT <-> RASS nicht im MES“) |
| ist_referenz.objekt | Lieferung oder Werkstück | – | – | – | – |
| ist_referenz.ereignis | Ereignis zum Vergleich mit der Simulation, z. B. `material_an_station`, `montage_start_RASS1` | – | – | – | – |
| ist_referenz.zeit | Zeitpunkt des Ereignisses | s | – | Modellzeit aus gebuchten Zeiten | tblfinstep (OpNo 215 erste Buchung bzw. Montageschritte) |
| ist_referenz.uhrzeit | dieselbe Zeit als Uhrzeit am 09.11.2026 | hh:mm:ss | – | gebucht | tblfinstep |

### data/testdaten/sensitivitaet/szenarien.csv – Sensitivitätsszenarien

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| szenario | Szenarioname (`PW-…` Parameterwahl, `AP-…` abschließende Prüfung, `alle`) | – | PK (szenario, parameter) | – | `docs/sensitivitaetsszenarien.md`, „2. Werte je Szenario“ und „4. Trennung von Parameterwahl und abschließender Prüfung“ |
| parameter | Parametername wie in PT | – | → PT.parameter | – | – |
| wert | Wert im Szenario | siehe `einheit` | – | – | ⚠ Szenarioannahme (Faktoren aus Q1/Median und Q3/Median, PT `fahrzeit_sensitivitaet`) |
| einheit | Einheit des Werts | – | – | – | – |
| rolle | Parameterwahl oder abschließende Prüfung | – | – | – | – |
| quelle | Herkunft und Rechenweg | – | – | – | – |

## 5. Eigene Dateien: Ereignisprotokoll und Prüfung

### ergebnisse/ereignisprotokoll_<regel>_<szenario>.csv – Ereignisprotokoll der Simulation

Geschrieben von `src/simulation.py`, gelesen von `src/pruefung.py`. Die Ereignisnamen und die Angaben im Feld `zustand` stehen in `docs/pruefprogramm.md`, „3. Ereignisnamen für Moritz“.

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| zeit | Zeitpunkt des Ereignisses | s | Reihenfolge = Zeilenfolge (gleichzeitige Ereignisse in Protokollreihenfolge, `docs/pruefprogramm.md`, „5. Grenzen“) | Modellzeit | Simulation |
| ereignis | Ereignisname, z. B. `zuordnung`, `material_an_station`, `bearbeitung_verpasst` | – | – | – | Simulation |
| id | Identität: Lieferung, Werkstück oder Fahrzeug, je nach Ereignis | – | → lieferungen.id, werkstueckbedarf.werkstueck, fahrzeuge.id | – | Simulation |
| ressource | beteiligte Ressource: Fahrzeug oder Station | – | → fahrzeuge.id bzw. Station | – | Simulation |
| zustand | weitere Angaben als `key=wert`, durch Leerzeichen getrennt (z. B. `ziel=RASS2 saetze=P1.1`, `grund=material`) | – | – | – | Simulation |

### data/pruefung_sonderparameter.csv – Sonderparameter der Sammelprüfung

| Feld | Bedeutung | Einheit | Schlüssel | Zeitbezug | Quelle |
|---|---|---|---|---|---|
| muster | Dateimuster der Protokolle, für die der Eintrag gilt | – | – | – | `docs/pruefprogramm.md`, „4. Aufruf“ |
| parameter | `umlaufzeit_<Station>` oder `kapazitaet` | – | – | – | wie oben |
| wert | Wert des Parameters | s bzw. Plätze | – | – | Testvorgabe (bisher nur T2) |
| begruendung | Begründung mit Fundstelle | – | – | – | Pflichtfeld |

## 6. Offene Lücken

- **Bedeutung nicht dokumentiert** und nur abgeleitet: `tblfinstepparameter.ParameterNo` (2 = Boxposition, 4 = Teilenummer), `tblstepdef.SqlWrite`, `tblbuffer.Rows`/`Columns`, `tblbufferpos.Booked`, `tbltopology` (alle Felder), `tblmachinereport` (ganze Tabelle bis auf `Busy`). Als Frage an das Labor festgehalten ist bisher nur, was hinter der Belegung der Boxplätze steckt (README, „Offene Fragen zu Schnittstellen und Anlagenregeln“, Punkt Labor/Lehrperson).
- **Dokumentiert, aber nicht gefüllt:** `TransportTime` (überall 0), `tblcarrier.LastResource` und `LastPosition` (überall 0), `tblagvdocked.ResourceId` (überall 0).
- **Lesart abweichend von der Dokumentation:** `tblfinorder.PlannedStart` ist in DI als „geplanter Start“ beschrieben; das Projekt liest ihn bei Kommissionieraufträgen als Anlagezeitpunkt (⚠ ANNAHME).
- **Einheiten offen:** `tblbufferpos.Quantity` und `QuantityMax` (Stück oder Positionen ist nicht dokumentiert); Zeitzone aller `datetime`-Felder.
