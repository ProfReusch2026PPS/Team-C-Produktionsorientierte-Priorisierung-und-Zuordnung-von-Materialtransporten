# Team C: Produktionsorientierte Priorisierung und Zuordnung von Materialtransporten

## Team

Die Aufgabenverteilung wurde am 19.11.2026 im Team abgestimmt.

| Arbeitspaket | Verantwortlich | Aufgaben |
| --- | --- | --- |
| A · MES-Daten und unabhängige Prüfung | **Viola Fürer** | MES-Daten aufbereiten, Datenlücken dokumentieren und Simulationsergebnisse unabhängig prüfen. |
| B · Transportregeln und Auswertung | **Orkun Yavas** | Die drei Zuordnungsregeln umsetzen, am Kleinstfall prüfen und die Versuchsergebnisse auswerten. |
| C · SimPy-Modell und Versuchsläufe | **Moritz Spieker** | Das SimPy-Modell und das Ereignisprotokoll erstellen sowie Basisfall, zwei Stressfälle und Sensitivitätsanalyse durchführen. |

### Arbeitspaket A – Stand 09.12.2026

Viola hat die Datenqualitätsanalyse der MES-Snapshots vom 09.11.2026 als Skript umgesetzt (`src/datenqualitaet_snapshots.py`). Das Befundregister enthält jetzt alle in der Aufgabenstellung verlangten Prüfarten, eine manuelle Stichprobe (Box 18) und die Verknüpfung Lieferung → Auftrag → Position → Schritt → Boxposition → Station für den Testlauf. Parametertabelle und Testdatensätze kennzeichnen Annahmen ausdrücklich; die Testdaten tragen jetzt die Satzzuordnung (`saetze`). Zusammenfassung: [`docs/datenqualitaet.md`](docs/datenqualitaet.md), Reihenfolge der Skripte: `CODE.md`, Abschnitt „Reihenfolge für Arbeitspaket A“.

Außerdem liegen vor: Boxinhalt, Verbrauch und Testannahmen zur Wiederkehr ([`docs/montage-rass2-boxinhalt-wiederkehr.md`](docs/montage-rass2-boxinhalt-wiederkehr.md)), Fahrzeitszenarien für die Sensitivitätsanalyse ([`docs/sensitivitaetsszenarien.md`](docs/sensitivitaetsszenarien.md)) und das Prüfprogramm P1–P12 ([`docs/pruefprogramm.md`](docs/pruefprogramm.md)). Den Gesamtbericht über alle Ereignisprotokolle schreibt `python -m src.pruefung_alle` nach [`ergebnisse/pruefbericht_alle.md`](ergebnisse/pruefbericht_alle.md); am 09.12.2026 bestanden alle neun Protokolle in `main` (Konkurrenzfall `fifo`/`gesamt`, T1–T5, T6b, T7) die Prüfung ohne Verstöße. Welche MES-Felder und eigenen Spalten das Projekt nutzt und was sie bedeuten, steht im Datenwörterbuch [`docs/datenwoerterbuch.md`](docs/datenwoerterbuch.md). Rohdaten sind nicht im Repository, da die MES-Abzüge Passwörter enthalten. Was Moritz und Orkun dafür noch erledigen müssen, steht unter [Offene Fragen zu Schnittstellen und Anlagenregeln](#offene-fragen-zu-schnittstellen-und-anlagenregeln-stand-09122026).

### Arbeitspaket B – Stand 08.12.2026

Orkuns FIFO-Übergabeschnittstelle und R1/R2-Prüffall liegen in `src/fifo_orkun.py`. Die produktionsorientierte Regel `regel_produktion` ist in `src/planer.py` umgesetzt; `src/produktion_orkun.py` prüft die Produktionspriorität und das bewusste Zurückhalten eines Fahrzeugs. Erwartete Zustandsdaten, Neuplanungsereignisse, Zielhierarchie, Aging und die Entscheidung zum Rückhaltehorizont sind in [`docs/produktionsregel-orkun.md`](docs/produktionsregel-orkun.md) dokumentiert. Die Regelparameter werden am Konkurrenzfall festgelegt; die abschließende Bewertung erfolgt anschließend auf getrennten Basis- und Stressfällen.

### Arbeitspaket C – Stand 03.12.2026

Nach der SimPy-Einarbeitung hat Moritz die Transportregeln `fifo` und `gesamt` mit Violas Konkurrenzdatensatz verbunden. In beiden Läufen erreichten L1 und L2 die Station RASS1 bei 123 und 133 s, L3 und L4 die Station RASS2 bei 378 und 388 s. Alle vier Lieferungen wurden abgeschlossen. Die unabhängige Prüfung meldete in beiden CSV-Protokollen keine Verstöße gegen die geprüften Transportregeln.

Vom Repository-Stamm aus lassen sich die Läufe und Prüfungen wiederholen.

```powershell
python -m src.simulation --regel fifo --szenario konkurrenz
python -m src.pruefung --protokoll ergebnisse/ereignisprotokoll_fifo_konkurrenz.csv
python -m src.simulation --regel gesamt --szenario konkurrenz
python -m src.pruefung --protokoll ergebnisse/ereignisprotokoll_gesamt_konkurrenz.csv
```

[Protokoll FIFO](ergebnisse/ereignisprotokoll_fifo_konkurrenz.csv) · [Protokoll gemeinsame Zuordnung](ergebnisse/ereignisprotokoll_gesamt_konkurrenz.csv) · [Arbeitsplan und Übungstests](docs/simpy-arbeitsplan.md)

## Projektstatus und fachliche Grundlage

**Stand 19.11.2026.** Die Zwischenpräsentation vom 18.11.2026 dokumentiert die Planungsaufgabe, den vorgesehenen Vergleich der drei Transportregeln und erste Befunde aus den MES-Snapshots. Die Umsetzung der Regeln, der SimPy-Simulation und der unabhängigen Prüfung sowie die Vergleichsversuche stehen als nächste Arbeitsschritte an.

Fachliche Grundlage ist `Pruefungsprojekte_IoT_Factory_Studierende(1).pdf`, Stand 30. Oktober 2026: Team C auf Seiten 4–5, gemeinsame Anforderungen und Abgaben auf Seiten 6–7 sowie Arbeitsrahmen und Zwischenstände auf Seite 1.

**Referenzpaket (Stand 14.12.2026):** Das Referenzpaket sind die MES-Datenbank-Snapshots vom 09.11.2026; ein weiteres Paket kommt nicht. Wichtig ist, dass die Regeln des Teams zu den Beobachtungen im Labor passen (Aussage von Prof. Reusch vom 12.12.2026, mündlich gegenüber einem Mitstudenten, an das Team weitergegeben). Was die Snapshots offenlassen, hat das Team als Modellgrundlage festgelegt: [`docs/referenzpaket-team-c.md`](docs/referenzpaket-team-c.md), A01–A13; Annahmen sind dort als solche gekennzeichnet. Das fachliche Simulationsmodell entwickelt das Team selbst. Ergebnisse oder Code anderer Teams werden nicht benötigt.

## Arbeitsüberblick: Vom ersten Laborbesuch bis zur Abgabe

**Arbeitsstand vom 19.11.2026.** Abgehakt sind Grundlagen und Entwürfe, die in der Zwischenpräsentation dokumentiert oder in der Teamabstimmung beschlossen wurden. **Aktualisiert am 09.12.2026:** Neu abgehakt ist nur, was im Repository nachweisbar ist, jeweils mit Fundstelle; Teilstände stehen als „Stand 09.12.2026“ beim Punkt. Die Zuordnung zu den Projektwochen richtet sich nach dem bestätigten Projektstart. Die Abschlusspräsentation findet am 16.12.2026 statt. Für die Fertigstellung ist Anfang Januar 2027 vorgesehen.

### 1. Vor dem Laborbesuch vorbereiten

- [x] Aufgabenstellung und Projektgrenze für Team C klären.
- [x] Die drei zu vergleichenden Transportregeln beschreiben und die Aufgabe von Chargenbildung und Auftragsfreigabe abgrenzen.
- [ ] Fragen aus der folgenden Laborcheckliste sammeln und priorisieren.
- [ ] Rollen für den Besuch verteilen: Ablauf beobachten, MES-/Datenfragen klären, Protokoll und offene Punkte festhalten. Die Zuordnung im Team erfolgt gemeinsam.
- [x] Verfügbarkeit des Referenzpakets, Datenzugang und zulässige Dokumentation erfragen. *Geklärt am 12.12.2026:* Das Referenzpaket sind die MES-Snapshots vom 09.11.2026, die dem Team vorliegen (Abschnitt „Projektstatus und fachliche Grundlage“); dokumentiert wird im Repository.

**Ergebnis:** Gemeinsames Aufgabenverständnis und vorbereitete Fragenliste.

### 2. Im Labor: Anlage und Regeln verstehen

Ziel des ersten Besuchs ist ein fachlich belastbares Prozessbild. Noch nicht bekannte Abläufe werden als offene Fragen festgehalten.

| Thema | Vor Ort beobachten oder erfragen | Festzuhaltender Nachweis |
| --- | --- | --- |
| Produktionsabschnitt | Welche Stationen und Produkte gehören zum Projekt? Wo liegen Start und Ende der Betrachtung? | Einfache Ablaufskizze mit Stationsbezeichnungen |
| Konkreter Montagefall | Einen Vorgang von Werkstückankunft über Materialversorgung bis Montageabschluss nachvollziehen | Beispiel mit Auftrag, Position, Schritt, Lieferung und Zielstation |
| Materialsatz und Box | Welche Komponenten und Mengen müssen gemeinsam vorliegen? Welche Boxinhalte sind zulässig? | Bestätigte Satz- und Boxregeln |
| Materialmangel | Wohin fährt ein unversorgtes Werkstück weiter? Wann und unter welchen Bedingungen kehrt es zurück? | Weiterfahr- und Wiederkehrregel; Beobachtung oder fachliche Bestätigung |
| Montagebereitschaft | Welche Vorgänger müssen beendet sein? Was passiert bei belegter Station? Welche Montagepriorität gilt? | Voraussetzungen einer nutzbaren Bearbeitungsmöglichkeit |
| Lieferbereitschaft | Wann gilt eine Lieferung als kommissioniert und verfügbar? Welche Angaben enthält die Versorgungsliste? | Definition und verfügbare Produktionsreferenzen |
| Robotinos | Welche Fahrzeuge sind zulässig? Welche Positionen, Zustände und Verfügbarkeiten sind bekannt? Ab wann ist ein Transport bindend? | Fahrzeugzustände und Bindungsregel |
| Transportzeiten | Sind Leer- und Lastfahrdauern sowie Be- und Entladezeiten vorhanden? Welche Messungen wären ergänzend möglich? | Parameterquelle, Einheit und Datenlücken |
| Übergabeplätze | Wie viele Plätze gibt es? Was geschieht bei voller Kapazität oder Sperrfenstern? | Kapazitäts-, Warte- und Übergaberegel |
| Lade- und Parkvorgänge | Welche Regeln sind bindend und was darf im Modell ausdrücklich ausgeblendet werden? | Bestätigte Modellabgrenzung |
| MES und Datenbank | Wo liegen Stammdaten, Aufträge, Positionen, Schritte, Bestände, Reservierungen und Historien? | Relevante Tabellen/Felder und Verknüpfungen |
| Zeitbezug | Welche Zeitstempel sind geplant, tatsächlich gemessen oder nur gebucht? Sind Fahrzeugbewegungen historisch aufgezeichnet? | Bedeutung der Zeitfelder und Eignung zur Zeitermittlung |

- [x] Den Grundablauf der Materialversorgung beschreiben und einen konkreten Produktionslauf von RASS1 bis RASS3 anhand der MES-Snapshots nachvollziehen.
- [x] Den Beispielablauf bis zur Verknüpfung von Lieferung, Materialsatz und Zielstation vervollständigen. *Belegt:* [`ergebnisse/verknuepfung_lieferungen_2026-11-09.csv`](ergebnisse/verknuepfung_lieferungen_2026-11-09.csv) (Testlauf 09.11.2026) und [`docs/montage-rass2-boxinhalt-wiederkehr.md`](docs/montage-rass2-boxinhalt-wiederkehr.md), Abschnitt „2. Boxinhalt und Verbrauch“ (Box 18 an RASS2).
- [ ] Genaue Wiederkehrregel bei Materialmangel und Kapazitäten der Übergabeplätze fachlich bestätigen. *Stand 09.12.2026:* Testannahmen W1–W3 ([`docs/montage-rass2-boxinhalt-wiederkehr.md`](docs/montage-rass2-boxinhalt-wiederkehr.md), „3. Testannahmen“) und 2 Boxplätze je RASS (`ergebnisse/parametertabelle.csv`, `boxplaetze_*`) sind dokumentiert; die fachliche Bestätigung durch Labor bzw. Referenzpaket fehlt.
- [ ] Beobachtete Abläufe von Aussagen der betreuenden Person und eigenen Annahmen unterscheiden.
- [ ] Ungeklärte Regeln mit zuständiger Ansprechperson und nächstem Klärungsschritt festhalten.
- [ ] Referenzpaket, Projektfrist und Umfangsbestätigung ansprechen. *Stand 14.12.2026:* Referenzpaket geklärt (12.12.2026, siehe oben); Projektfrist und Umfangsbestätigung offen.
- [ ] Keine Änderungen an der produktiven Anlage vornehmen.

**Ergebnis:** Laborprotokoll mit Prozessskizze, Beispielablauf, bestätigten Regeln, verfügbaren Daten und offenen Fragen. Ein fehlender Materialfall muss nicht künstlich ausgelöst werden; die Anlagenlogik kann fachlich geklärt werden.

### 3. Nach dem Besuch: Daten und Modellgrenze festlegen

- [ ] Beobachtungen zeitnah gemeinsam abgleichen und Widersprüche klären.
- [x] Referenzpaket prüfen, sobald es vorliegt; Beobachtungen mit den verbindlichen Projektregeln abgleichen. *Erledigt 14.12.2026:* Das Referenzpaket sind die MES-Snapshots (Abschnitt „Projektstatus und fachliche Grundlage“). Die Festlegungen A03, A05–A08 und A12 der Modellgrundlage ([`docs/referenzpaket-team-c.md`](docs/referenzpaket-team-c.md)) sind gegen die Snapshot-Auswertungen und die M5-Läufe geprüft: Abweichung bei A07 (Weg RASS2 → RASS3 im Modell 30 s, in den MES-Daten mindestens 39 s), A05/A06 bestätigt mit offener Frage zur Zahl der vollen Boxen je RASS ([`docs/gegenpruefung-m5.md`](docs/gegenpruefung-m5.md), Abschnitte 2 und 4).
- [x] Datenwörterbuch erstellen: Objekt, Feld, Bedeutung, Einheit, Schlüssel, Zeitbezug und Quelle. *Belegt:* [`docs/datenwoerterbuch.md`](docs/datenwoerterbuch.md).
- [x] Lieferung → Auftrag → Position → Arbeitsschritt → Materialsatz → Zielstation anhand eines Beispiels verknüpfen. *Belegt:* [`ergebnisse/verknuepfung_lieferungen_2026-11-09.csv`](ergebnisse/verknuepfung_lieferungen_2026-11-09.csv) (Lieferung → Kommissionierauftrag → Produktionsauftrag, Position → Schritte → Boxpositionen → Zielstation); Befundregister, Zeile „tblfinstepparameter / tblboxpos“. Durch einen Box-Snapshot bestätigt ist das Beispiel an RASS2 (Box 18), an RASS1 und RASS3 fehlt die Teilenummer im Schrittparameter.
- [x] MES-Snapshots sichten und wesentliche Datenlücken erfassen. Dazu gehören fehlende belastbare Fahrzeiten und die fehlende historische Fahrzeugzuordnung.
- [x] Die fachliche Modellgrenze im Entwurf dokumentieren.
- [x] Fahrzeiten durch Messwerte oder dokumentierte Szenarioannahmen festlegen. *Belegt:* dokumentierte Szenarioannahme, Messwerte gibt es nicht (`TransportTime` = 0): `ergebnisse/parametertabelle.csv`, Parameter `fahrzeit_*`; [`docs/parameter-und-testdaten.md`](docs/parameter-und-testdaten.md), „Entscheidungen“; Varianten in [`docs/sensitivitaetsszenarien.md`](docs/sensitivitaetsszenarien.md).
- [x] Datenqualität mit ausführbaren Regeln und mindestens einer manuellen Stichprobe untersuchen.
- [x] Befunde mit Anzahl, Anteil, Beispiel, Behandlung und Modellfolge erfassen; Rohdaten unverändert lassen.
- [x] Parameterherkunft trennen: MES-Wert, Ableitung, Beobachtung oder Szenarioannahme.
- [ ] Modellgrenze, Kapazitäten, Ereignisse und Zustandsübergänge dokumentieren und den Umfang abstimmen. *Stand 09.12.2026:* Kapazitäten in `ergebnisse/parametertabelle.csv`, Ereignisse in [`docs/pruefprogramm.md`](docs/pruefprogramm.md), „3. Ereignisnamen für Moritz“, Anlagenregeln T3/T5 in [`docs/simpy-arbeitsplan.md`](docs/simpy-arbeitsplan.md), „Projekttests für das SimPy-Modell“; eine zusammenhängende Beschreibung der Zustandsübergänge und die Abstimmung des Umfangs fehlen.

**Ergebnis bis Ende Projektwoche 2:** Erste Datenqualitätsanalyse, abgestimmte Modellabgrenzung, Parameterübersicht und Arbeitsplan. Fehlende historische Fahrdaten werden als Datenlücke ausgewiesen.

### 4. Referenzplanung und Simulation aufbauen

- [x] Den Aufbau aus Planer, SimPy-Simulation mit Ereignisprotokoll und unabhängiger Prüfung skizzieren.
- [ ] Gemeinsame Ein- und Ausgaben für Planer, Simulation und unabhängige Prüfung definieren. *Stand 09.12.2026:* Eingaben in [`docs/parameter-und-testdaten.md`](docs/parameter-und-testdaten.md), Ereignisprotokoll in [`docs/pruefprogramm.md`](docs/pruefprogramm.md), „3. Ereignisnamen für Moritz“, Felder für `regel_produktion` in [`docs/produktionsregel-orkun.md`](docs/produktionsregel-orkun.md), „Erwartete Felder in `zustand`“; die Übergabe dieser Felder durch die Simulation ist noch offen (SimPy-Arbeitsplan, M4).
- [x] Referenz 1 umsetzen: Eingangsreihenfolge mit jeweils kürzester zulässiger Leerfahrtdauer. FIFO ist in `src/planer.py` umgesetzt; Übergabeschnittstelle und R1/R2-Prüffall: `src/fifo_orkun.py`.
- [x] Referenz 2 umsetzen: gemeinsame Zuordnung mit möglichst geringer gesamter Leerfahrtdauer (`regel_gesamt` in `src/planer.py`).
- [ ] SimPy-Modell mit mindestens zwei Fahrzeugen und mindestens zwei um Transporte konkurrierenden Stationen aufbauen; Stationszahl gemäß [`docs/referenzpaket-team-c.md`](docs/referenzpaket-team-c.md), A01 (RASS1–RASS3). *Stand 09.12.2026:* Konkurrenzfall mit R24/R25 und RASS1/RASS2 läuft (`src/simulation.py`, Szenario `konkurrenz`); die Stationszahl gemäß Referenzpaket ist offen. *Stand 14.12.2026:* Festgelegt in A01; die M5-Läufe nutzen R24/R25 und RASS1–RASS3 ([`docs/m5-uebergabe.md`](docs/m5-uebergabe.md)).
- [ ] Transportkette, Fahrzeugpositionen, Übergabekapazitäten und Ressourcenbindung abbilden. *Stand 09.12.2026:* Fahrzeugbindung (T4) und volle Übergabeplätze mit vorgegebener Freigabe (T5) sind geprüft; die automatische Platzfreigabe ist offen ([`docs/simpy-arbeitsplan.md`](docs/simpy-arbeitsplan.md), „Meilensteine“, M4).
- [ ] Montagevoraussetzungen, Komponentenverbrauch sowie Weiterfahrt und Wiederkehr abbilden. *Stand 09.12.2026:* In T1, T2 und T6b umgesetzt und ohne Verstöße geprüft; T6a (unvollständiger Materialsatz) ist offen ([`docs/simpy-arbeitsplan.md`](docs/simpy-arbeitsplan.md), „Meilensteine“, M4).
- [ ] Planung nur zu festgelegten Ereignissen und mit dem dann bekannten Zustand aufrufen. *Stand 09.12.2026:* `src/simulation.py` ruft die Regel bei Lieferbereitschaft, Fahrzeugfreigabe und Rückkehr nach einem Entzug auf. Werkstückankunft und Montageende als Auslöser ([`docs/produktionsregel-orkun.md`](docs/produktionsregel-orkun.md), „Neuplanung / Trigger in SimPy“) fehlen noch.
- [ ] Ereignisprotokoll, Regeln für gleichzeitige Ereignisse, Endkriterium und maximale Laufzeit ergänzen. *Stand 09.12.2026:* Ereignisprotokoll und Regel für gleichzeitige Ereignisse (T3) sind vorhanden; Endkriterium und maximale Laufzeit sind nicht dokumentiert (im Code `max_zeit` = 10 000 s).
- [ ] Einen kleinen Ablauf von Hand durchgehen und mit dem simulierten Zeitprotokoll vergleichen. *Stand 09.12.2026:* Die Handrechnung in [`docs/sensitivitaetsszenarien.md`](docs/sensitivitaetsszenarien.md), „6. Vorschau: Wirkung im Konkurrenzfall“ (Ankunft 123/133/378/388 s), stimmt mit `material_an_station` in `ergebnisse/ereignisprotokoll_fifo_konkurrenz.csv` und `…_gesamt_konkurrenz.csv` überein. Die Zuordnung darin ist aber mit `regel_fifo` und `regel_gesamt` berechnet; ob das als Ablauf von Hand gilt, ist offen.

**Ergebnis bis Ende Projektwoche 4:** Lauffähiger Referenzplaner mit Simulation und Ereignisprotokoll gemäß Meilenstein. Beide Referenzregeln müssen spätestens für den abschließenden Vergleich verfügbar sein.

### 5. Unabhängige Prüfung und eigene Regel entwickeln

Die Prüfung wird bereits beim Aufbau der Referenzsimulation mitentwickelt.

- [x] Mengenbilanz, Satzvollständigkeit, Vorgängerfolge, Kapazitäten und eindeutige Aufgaben-/Fahrzeugbindung unabhängig prüfen. *Belegt:* Prüfregeln P1–P12 in `src/pruefung.py` ([`docs/pruefprogramm.md`](docs/pruefprogramm.md), „1. Regeln im Überblick“: Mengenbilanz P7, Satzvollständigkeit P6, Vorgängerfolge P8, Kapazitäten P5 und P9, Bindung P1, P2 und P11), angewandt auf alle Protokolle in [`ergebnisse/pruefbericht_alle.md`](ergebnisse/pruefbericht_alle.md). Die Prüfung der Versuchsläufe folgt, sobald sie vorliegen.
- [x] Absichtlich fehlerhafte Ergebnisse erzeugen und nachweisen, dass die Prüfung Verstöße erkennt. *Belegt:* `python -m src.pruefung --selbsttest` (Funktion `selbsttest` in `src/pruefung.py`, 26 Fälle, darunter für jede Regel P1–P12 mindestens ein absichtlich fehlerhaftes Protokoll) und [`docs/pruefprogramm.md`](docs/pruefprogramm.md), „4. Aufruf“ (absichtlich fehlerhafte Protokolle in der Sammelprüfung).
- [x] Einen ersten Entwurf der produktionsorientierten Regel erstellen. Vorrang haben Lieferungen, die voraussichtlich eine anstehende Montage ermöglichen.
- [x] Die produktionsorientierte Regel umsetzen und die Produktionswirkung am Beispiel prüfen (`regel_produktion`; Prüffälle in `src/produktion_orkun.py`).
- [x] Zielhierarchie, Gleichstände, Aging und bewusstes Zurückhalten dokumentieren (`docs/produktionsregel-orkun.md`).
- [x] Nur zum Entscheidungszeitpunkt bekannte Informationen verwenden; erwartete Zustandsfelder und Neuplanungsereignisse sind in `docs/produktionsregel-orkun.md` festgelegt.
- [ ] Für einen kleinen Fall alle zulässigen Alternativen vollständig enumerieren und das Verfahren daran bewerten.
- [ ] Einen nachvollziehbaren Fall zeigen, in dem eine verspätete Lieferung den Montageablauf tatsächlich verändert. *Stand 09.12.2026:* Modelltest T2 zeigt den Ablauf (Material nach dem Werkstück, `bearbeitung_verpasst` mit `grund=material`, Wiederkehr, Montage danach; [`docs/simpy-arbeitsplan.md`](docs/simpy-arbeitsplan.md), „Projekttests für das SimPy-Modell“). Ein Fall aus dem Regelvergleich fehlt.

**Ergebnis:** Drei vergleichbare Planungsverfahren und eine nachweislich wirksame Regelprüfung. Eine Leistungsverbesserung der eigenen Regel ist zu untersuchen und wird nicht vorausgesetzt.

### 6. Vergleichsversuche durchführen und auswerten

- [x] Basisfall, zwei Stressfälle und Sensitivitätsanalyse im Entwurf festlegen.
- [x] Materialbedingt verpasste Bearbeitungsmöglichkeiten als Hauptkennzahl festlegen.
- [ ] Kennzahlen und Bezugspunkte festlegen, insbesondere die Vergleichsbasis für Verzögerungen von Montagebeginn und -abschluss.
- [ ] Basisfall mit gleichmäßigem Produktionsbedarf durchführen.
- [ ] Stressfall mit gleichzeitig versorgungsbedürftigen Stationen und unterschiedlichen Bearbeitungsmöglichkeiten durchführen.
- [ ] Stressfall mit zeitweiligem Entzug eines freien Fahrzeugs durchführen.
- [ ] Alle drei Regeln je Fall mit denselben Eingaben, Abläufen und Ressourcen vergleichen.
- [ ] Hauptvergleich mit festen Dauern durchführen.
- [ ] Eine aus der Datenanalyse begründete Unsicherheit untersuchen, etwa Fahrdauern oder Werkstückankunftszeiten. *Stand 09.12.2026:* Fahrzeit als Unsicherheit gewählt, Szenarien festgelegt ([`docs/sensitivitaetsszenarien.md`](docs/sensitivitaetsszenarien.md), `data/testdaten/sensitivitaet/szenarien.csv`); die Läufe fehlen.
- [ ] Parameterwahl und abschließende Prüfung auf getrennten Szenarien durchführen.
- [ ] Verpasste Bearbeitungsmöglichkeiten, Montageverzögerungen, erledigte/offene Montagevorgänge, Leerfahrtdauer, Transportwartezeiten und Fahrzeugbelegung auswerten.
- [ ] Tatsächliche materialbedingte Stationsstillstände separat erfassen und Verzögerungsursachen begründen.
- [ ] Offene Arbeit und Zustände am Laufende sowie Stillstände ohne Fortschritt berichten. *Stand 09.12.2026:* Die Prüfung meldet offene Einheiten je Protokoll ([`ergebnisse/pruefbericht_alle.md`](ergebnisse/pruefbericht_alle.md)); für die Versuchsläufe und für Stillstände ohne Fortschritt fehlt das noch.

**Ergebnis:** Reproduzierbare Basis- und Stressvergleiche, Sensitivitätsanalyse und begründete Aussage, unter welchen Bedingungen welche Regel vorteilhaft ist.

### 7. Abgabe fertigstellen

- [ ] Hausarbeit fortlaufend aus Datenbefunden, Modellentscheidungen und Versuchsergebnissen aufbauen.
- [ ] Datenherkunft, Aufbereitung, Parameter und alle wesentlichen Annahmen nachvollziehbar dokumentieren. *Stand 09.12.2026:* Für die MES-Daten erledigt ([`docs/datenqualitaet.md`](docs/datenqualitaet.md), `ergebnisse/befundregister_snapshots_2026-11-09.csv`, `ergebnisse/parametertabelle.csv`, [`docs/datenwoerterbuch.md`](docs/datenwoerterbuch.md)); die Annahmen aus den Versuchsläufen fehlen noch.
- [ ] Python-Code mit Abhängigkeiten, Ein-/Ausgaben und Beispielaufrufen beschreiben. *Stand 09.12.2026:* `CODE.md` (Aufrufe, Reihenfolge für Arbeitspaket A) und `requirements.txt` liegen vor; für den Endstand zu aktualisieren.
- [ ] Gesamten Ablauf von der Aufbereitung bis zur unabhängigen Prüfung erneut ausführen.
- [ ] Ergebnisse, Grenzen und Handlungsempfehlung gemeinsam prüfen.
- [ ] Abgabeumfang und Termin mit den bestätigten Vorgaben abgleichen.

**Ergebnis bis zum bestätigten Abgabetermin:** Hausarbeit, lauffähiger Code und reproduzierbare Nachweise. Die Aussage bleibt auf den modellierten Produktionsabschnitt begrenzt.

### Zusammenarbeit und nächste Schritte

- [x] Verantwortliche für alle drei Arbeitspakete festlegen. Die Zuordnung steht im Abschnitt [Team](#team).
- Viola stellt Orkun und Moritz einen gemeinsamen Testdatensatz bereit.
- Orkun stellt Moritz die Zuordnungsregeln über eine Schnittstelle bereit, die das Team gemeinsam festlegt.
- Moritz gibt die Ereignisprotokolle an Viola zur unabhängigen Prüfung und an Orkun zur Auswertung weiter.

Anlagenverständnis, Schnittstellen und Ergebnisinterpretation stimmt das Team gemeinsam ab.

#### Offene Fragen zu den Testdatensätzen (Stand 25.11.2026)

Die Testdatensätze liegen in `data/testdaten/`, Erläuterungen in [`docs/parameter-und-testdaten.md`](docs/parameter-und-testdaten.md).

- [x] **Moritz:** Be- und Entladezeit für den Konkurrenztest auf jeweils 0 s gesetzt. Die vier Ankunftszeiten stimmen mit der Handrechnung überein.
- [x] **Moritz mit Viola:** Boxinhalt und Verbrauch je Werkstück klären. Trägt eine Box den vollständigen Materialsatz für alle vorgesehenen Werkstücke eines Auftrags an der Station? Ja, präzisiert: Die Box gehört zum Kommissionierauftrag und trägt je einen vollständigen Satz für jedes an der Station zu versorgende Werkstück, auch aus verschiedenen Produktionsaufträgen (am 07.12.2026 aus den MES-Daten belegt, siehe [`docs/montage-rass2-boxinhalt-wiederkehr.md`](docs/montage-rass2-boxinhalt-wiederkehr.md)).

#### Offene Fragen zu Schnittstellen und Anlagenregeln (Stand 09.12.2026)

Was Arbeitspaket A von Moritz und Orkun noch braucht. Nur, was die Aufgabenstellung verlangt oder ohne das der Code bricht; alles andere passt die Prüfung selbst an.

**Schon erledigt** (Szenario `t1`, inzwischen in `main`): Satzangabe in `lieferbereit` (`saetze=…`), Stationsnamen RASS1–RASS3, Ereignisse `werkstueck_ankunft`, `montage_start`, `komponente_verbraucht`, `montage_ende`. Das T1-Protokoll besteht die unabhängige Prüfung ohne Verstöße.

- [x] **Moritz:** Verpasste Bearbeitung, Weiterfahrt und Wiederkehr bei Materialmangel protokollieren. *Warum:* Aufgabenstellung S. 5 („die ausgefallene Bearbeitungsmöglichkeit [wird] protokolliert und der Werkstückzustand nach der … Weiterfahr- und Wiederkehrregel fortgeschrieben“) und S. 7. *Nachlesen:* Namensvorschlag `bearbeitung_verpasst` (`grund=material|station_belegt|vorgaenger`) und `weiterfahrt` in [`docs/pruefprogramm.md`](docs/pruefprogramm.md), Abschnitt 3; andere Namen übernimmt die Prüfung. Umlaufzeit für RASS1 bis RASS3: 150 s, Spanne 150–195 s (`ergebnisse/parametertabelle.csv`, `umlaufzeit_RASS1_bis_RASS3`). *Erledigt (PR #11):* T2 protokolliert `bearbeitung_verpasst` mit `grund=material`, `weiterfahrt` und die Wiederkehr als erneute `werkstueck_ankunft`, T6b dasselbe mit `grund=vorgaenger`; P10 prüft beides ohne Verstöße ([`docs/simpy-arbeitsplan.md`](docs/simpy-arbeitsplan.md), „Meilensteine“, M4; [`ergebnisse/pruefbericht_alle.md`](ergebnisse/pruefbericht_alle.md)).
- [x] **Moritz:** Fahrzeugentzug (T7) festlegen und dokumentieren. *Warum:* Aufgabenstellung S. 5 (Versuch „zeitweiser Fahrzeugentzug“, nur im freien Zustand). *Festgelegt am 08.12.2026 (⚠ ANNAHME bis zum Referenzpaket):* **T3** – bei gleicher Zeit zuerst `material_an_station`, dann `werkstueck_ankunft`; die Montage startet sofort (Aufgabenstellung S. 7: „eindeutige Regeln für gleichzeitige Ereignisse“). **T5** – bei vollem Übergabeplatz wartet der Robotino mit der Box an der Station und bleibt gebunden; `material_an_station` und `fahrzeug_frei` erst, wenn ein Platz frei ist; die Wartezeit zählt als Transportwartezeit (Aufgabenstellung S. 4: „Übergabekapazitäten und beauftragte Transporte bleiben bindend“). Ein Platz wird frei, sobald der letzte Satz der Box verbraucht ist; die Abholung der leeren Box wird nicht modelliert (Leerboxrückführung gehört zu Team A, Aufgabenstellung S. 2). Details und Beobachtung aus den Snapshots: [`docs/pruefprogramm.md`](docs/pruefprogramm.md), Abschnitt 5. *Erledigt (PR #11):* T7 umgesetzt und dokumentiert, P12 ohne Verstöße ([`docs/simpy-arbeitsplan.md`](docs/simpy-arbeitsplan.md), „Meilensteine“, M4). Offen bleibt die automatische Platzfreigabe in T5 (ebd.).
- [ ] **Moritz und Orkun:** Neuplanung auch bei Änderung des Produktionsbedarfs (z. B. Werkstückankunft) und welche Angaben `regel_produktion` als `zustand` braucht. *Warum:* Aufgabenstellung S. 5 (neu geplant wird „bei Lieferbereitschaft, Fahrzeugfreigabe und relevanten Änderungen des Produktionsbedarfs“) und S. 4 („Berücksichtigen Sie, ob eine Lieferung eine anstehende Bearbeitung ermöglicht oder zunächst Vorrat erhöht“). *Nachlesen:* Satzangabe `saetze` in `lieferungen.csv`, Bedarf in `werkstueckbedarf.csv` (`bedarf_ab`, `montage_dauer`). *Stand 09.12.2026:* Auslöser und `zustand`-Felder sind festgelegt ([`docs/produktionsregel-orkun.md`](docs/produktionsregel-orkun.md), „Neuplanung / Trigger in SimPy“ und „Erwartete Felder in `zustand`“). In `src/simulation.py` löst `werkstueck_ankunft` noch keine Planung aus, und `regel_produktion` ist noch nicht integriert (SimPy-Arbeitsplan, M4).
- [x] **Orkun:** Darf eine Regel ein freies Fahrzeug kurz zurückhalten, statt sofort eine Vorratslieferung zu fahren? *Warum:* Davon hängt ab, ob die eigene Regel im Konkurrenzfall besser sein kann, und ob der Dispatcher dafür einen weiteren Auslöser braucht. *Erledigt:* Ja, unter Bedingungen; die nächste Lieferbereitschaft löst die Neuplanung aus ([`docs/produktionsregel-orkun.md`](docs/produktionsregel-orkun.md), „Entscheidung zum Zurückhalten“; Prüffall 2 in `src/produktion_orkun.py`).
- [x] **Moritz und Orkun:** Trennung bestätigen: Parameterwahl nur im Konkurrenzfall (`PW-…`), abschließende Prüfung mit Basis- und Stressfällen (`AP-…`). *Warum:* Aufgabenstellung S. 7 („Parameterwahl und abschließende Prüfung erfolgen auf getrennten Szenarien“). *Nachlesen:* [`docs/sensitivitaetsszenarien.md`](docs/sensitivitaetsszenarien.md), Abschnitt 4. *Erledigt:* Orkun in [`docs/produktionsregel-orkun.md`](docs/produktionsregel-orkun.md), „Vergleichsläufe und Eingabedateien“, Moritz in [`docs/simpy-arbeitsplan.md`](docs/simpy-arbeitsplan.md), „Versuchsplan und Übergaben“. Die Bezeichnungen `PW-…`/`AP-…` nennen beide nicht ausdrücklich.
- [x] Moritz erstellt die Eingabedateien für den Basisfall und beide Stressfälle. Mit Viola am 07.12.2026 vereinbart. Der Bearbeitungsstand steht unter M5 im [SimPy-Arbeitsplan](docs/simpy-arbeitsplan.md).
- [ ] **Labor/Lehrperson:** Weg eines Werkstückträgers an Station 10 und Umlaufzeit oder Bandgeschwindigkeit. Außerdem: Wie viele volle Boxen kann eine RASS gleichzeitig aufnehmen? Die Snapshots deuten auf eine (zweiter Platz reserviert, danach mit der leeren Box belegt); das Modell rechnet mit 2 Plätzen ([`docs/referenzpaket-team-c.md`](docs/referenzpaket-team-c.md), A05). *Geklärt am 12.12.2026:* Das Referenzpaket sind die MES-Snapshots (Abschnitt „Projektstatus und fachliche Grundlage“). Weiterfahr- und Wiederkehrregel und Montageprioritäten hat das Team als Modellgrundlage festgelegt (ebd., A08 und A09; Umlaufzeit 150 s, ⚠ ANNAHME W1). Offen bleibt der Weg an Station 10 (150 oder 195 s). *Nachlesen:* [`docs/montage-rass2-boxinhalt-wiederkehr.md`](docs/montage-rass2-boxinhalt-wiederkehr.md), „Offene Punkte“.

*Hinweis zum Prüfen von Modelltests:* T2 aus [`docs/simpy-arbeitsplan.md`](docs/simpy-arbeitsplan.md) entspricht einer Umlaufzeit von 20 s an RASS1 (Ankunft 20 s, Wiederkehr bei 40 s). Prüfaufruf: `python -m src.pruefung --protokoll <T2-Protokoll> --umlaufzeit RASS1=20`.

Als theoretische Unterstützung dienen insbesondere die Lehrunterlagen zu Datenverwaltung (Kapitel 02), Reihenfolgeregeln (Kapitel 05), Produktionslogistik (Kapitel 11), MES-Ereignissen (Kapitel 12) und logistischen Zielkonflikten (Kapitel 13). Verbindliche projektspezifische Regeln folgen aus Aufgabenstellung, Referenzpaket und bestätigter Abstimmung.

Viola ergänzt das Befundregister. Moritz klärt mit Viola die Wiederkehr bei Materialmangel sowie Komponenten und Verbrauch je Werkstück für die Montagefälle T1 und T2. Orkuns beide Referenzregeln sind im Konkurrenzfall integriert.

## Projektziel und Abgrenzung

Entwickelt werden soll ein Python-Verfahren, das entscheidet, **welche bereits kommissionierte, bereitstehende Lieferung welches zulässige Robotino-Fahrzeug als Nächstes übernimmt**. Ziel ist, anstehende Bearbeitungsmöglichkeiten der Montage rechtzeitig mit Material zu versorgen. Eine kurze Leerfahrt allein genügt dafür nicht.

Fehlt Material, fährt das Werkstück gemäß Anlagenlogik weiter. Eine Bearbeitungsmöglichkeit kann dadurch entfallen und erst bei einer späteren Wiederkehr erneut entstehen. Die Transportentscheidung muss deshalb an Werkstückankünfte, Vorgängerabschlüsse, Stationsbelegung und verfügbare vollständige Materialsätze gekoppelt werden.

Der Schwerpunkt liegt auf Bedienreihenfolge und Fahrzeugzuordnung. Dabei gelten:

- Boxinhalt, Liefermenge und Bereitstellungszeitpunkt sind vorgegeben und erfüllen bestätigte Satz- und Boxregeln.
- Team C bildet keine Chargen und verändert keine Produktionsfreigaben oder Montageprioritäten.
- Reservierungen, bereits freigegebene Aufträge, begonnene Vorgänge und beauftragte Transporte bleiben bindend.
- Fahrzeugverfügbarkeit und begrenzte Übergabekapazitäten sind einzuhalten.
- Navigation, Kollisionsvermeidung und Ladungsbergung bei Ausfällen gehören nicht zum Umfang.
- Die Bearbeitung erfolgt offline; Änderungen am produktiven System sind nicht vorgesehen.

Aussagen gelten ausschließlich für den dokumentierten Produktionsabschnitt. Änderungen bestätigter Modellgrenzen sind fachlich zu begründen und mit der Lehrperson abzustimmen.

## Datengrundlage und Datenqualität

Jede Lieferung muss zu Produktionsauftrag, Position, Arbeitsschritt, vollständigem Materialsatz und Zielstation nachvollziehbar verknüpft werden. Zu untersuchen sind die relevanten MES-Tabellen und Felder sowie verfügbare Bestands-, Zeit- und Fahrzeugdaten. Eine feste Versorgungsliste enthält die Produktionsreferenzen.

### Erste Sichtung des Factory-Datenbankexports

Der SQL-Export vom 7. August 2026 enthält historische Fertigungsdaten, Stammdaten und einen Exportstand der Boxen und Puffer. Die folgende Zuordnung dient als Ausgangspunkt für die Datenprüfung.

| Tabellen | Bedeutung für Team C |
| --- | --- |
| `tblfinorder`, `tblfinorderpos`, `tblfinstep` | Historische Aufträge, Positionen und Schritte. `tblfinstep` enthält Ressourcenbezug, Soll- und Ist-Zeiten sowie den vorgesehenen Folgeschritt. |
| `tblstepdef`, `tblresourceoperation`, `tblparts` | Arbeitsplandefinitionen, Vorgabezeiten je Ressource und Operation sowie Teilestammdaten. |
| `tblbox`, `tblboxpos`, `tblboxdef` | Boxen, erfasste Inhalte und Boxaufbau. Auftragsnummer und Position bieten einen Ansatz zur Zuordnung eines Materialsatzes. |
| `tblbuffer`, `tblbufferpos` | Puffer und Pufferpositionen mit Mengen, Boxbezug und Buchungsmerkmal. Feldbedeutungen und Übergabekapazitäten fachlich bestätigen. |
| `tblresource`, `tblagvdocked`, `tbltopology` | Ressourcen, AGV-Andockzuordnungen und Anlagenverbindungen. In `tblagvdocked` steht bei allen sechs Einträgen die Ressourcen-ID `0`. Die Bedeutung ist offen. |

`tblorder`, `tblorderpos` und `tblstep` enthalten im Export keine Datensätze. **Erste manuelle Stichprobe:** Einen konkreten Montageschritt aus `tblfinstep` über `ONo` und `OPos` bis zur Auftragsposition, Station und einem passenden Boxeintrag verfolgen. Dabei fehlende Zuordnungen und Mehrfachtreffer dokumentieren.

**Offen für die Simulation:** Zeitpunkt der Lieferbereitschaft, getrennte Leer- und Lastfahrdauern sowie Weiterfahrt und Wiederkehr bei Materialmangel. Bei der ersten Sichtung wurde keine belastbare Robotino-Fahrhistorie gefunden. Die Bedeutung von `TransportTime` und den Zeitstempeln ist vor ihrer Verwendung als Modellparameter zu bestätigen. Box- und Pufferdaten zeigen den Exportstand.

### Vorgesehene Datenprüfung

Geprüft werden Bedeutung, Einheiten und Zeitbezug, fehlende Werte, doppelte Schlüssel, widersprüchliche Statusangaben, Mengen- und Zeitplausibilität sowie fehlende Referenzen und Mehrfachzählungen bei Verknüpfungen.

Jeder Befund wird mit folgenden Angaben dokumentiert:

| Angabe | Inhalt |
| --- | --- |
| Prüfregel | Fachliche und ausführbare Bedingung |
| Umfang | Anzahl geprüfter Datensätze |
| Auffälligkeiten | Anzahl und Anteil auffälliger Datensätze |
| Beispiel | Nachvollziehbare Datensatzreferenz |
| Behandlung | Bereinigung, Ausschluss oder begründete Übernahme |
| Modellfolge | Auswirkung auf Planung, Simulation und Aussagekraft |

Ausführbare Prüfungen und mindestens eine manuelle Datenstichprobe sind vorgesehen. Bereinigungen und Ausschlüsse müssen reproduzierbar sein; Rohdaten bleiben unverändert.

MES-Werte, abgeleitete Werte, ergänzende Beobachtungen und Szenarioannahmen werden klar getrennt. Ein Exportzustand belegt keine historische Bestands- oder Bewegungsfolge. Historische Fahrzeugpositionen und Bewegungen werden nur aus geeigneten Aufzeichnungen rekonstruiert. Zeitstempeldifferenzen sind nicht automatisch reine Fahr- oder Bearbeitungszeiten; Luftlinienentfernungen werden nicht ungeprüft als Fahrdauern verwendet. Datenlücken bleiben auch bei ergänzenden Szenariodaten ausdrücklich dokumentiert.

## Planungsverfahren

Die folgenden drei Regeln werden unter vergleichbaren Bedingungen untersucht:

| Verfahren | Entscheidung |
| --- | --- |
| Referenz 1: Eingangsreihenfolge | Anforderungen in Eingangsreihenfolge bedienen und jeweils das zulässige Fahrzeug mit der kürzesten Leerfahrtdauer zuordnen. |
| Referenz 2: Gemeinsame Zuordnung | Lieferungen und Fahrzeuge gemeinsam mit möglichst geringer gesamter Leerfahrtdauer zuordnen. |
| Eigene produktionsorientierte Regel | Lieferungen und Fahrzeuge anhand ihrer erwarteten Produktionswirkung auswählen und zuordnen. |

Für die eigene Regel soll insbesondere unterschieden werden, ob eine Lieferung eine bevorstehende Bearbeitung ermöglicht oder zunächst nur Vorrat erhöht. Unbegründete Dringlichkeitspunkte ersetzen diesen Produktionsbezug nicht.

Entscheidungsgrößen, zulässige Alternativen, Nebenbedingungen und Entscheidungshorizont werden formal definiert. Als zu begründende Zielhierarchie ist vorgesehen: zuerst geringe materialbedingte Montageverzögerung, anschließend geringer Transportaufwand. Regeln für Gleichstände und lange wartende Lieferungen werden ausdrücklich festgelegt. Die konkrete Ausgestaltung folgt der Daten- und Systemanalyse.

Für einen kleinen Fall werden alle zulässigen Alternativen vollständig enumeriert und mit dem Verfahren verglichen. Eine optimale Einzelentscheidung belegt keinen insgesamt optimalen Anlagenablauf.

## Simulationsanforderungen

Vorgesehen ist eine eigene ereignisdiskrete **SimPy-Simulation** mit mindestens zwei Fahrzeugen und den Montagestationen des vorgegebenen Produktionsabschnitts. Mindestens zwei Stationen konkurrieren um Transportkapazität; die Stationszahl (RASS1–RASS3) legt [`docs/referenzpaket-team-c.md`](docs/referenzpaket-team-c.md), A01, fest.

### Produktions- und Transportablauf

Abzubilden sind:

1. Werkstückankünfte, technische Vorgängerbeziehungen, Stationsbelegung, Bearbeitungsdauern und Komponentenbedarfe.
2. Lieferbereitschaft, Zuordnung und Fahrzeugbindung.
3. Leerfahrt, Beladung, Lastfahrt, Entladung und Materialzugang.
4. Montagebeginn, Komponentenverbrauch und Montageende.
5. Weiterfahrt und Wiederkehr bei fehlendem Material nach der vorgegebenen Anlagenlogik.

Montage setzt einen vollständigen Materialsatz in einer zulässigen Box voraus. Fahrzeugpositionen werden fortgeschrieben. Fahrzeuge, Übergabeplätze und weitere Ressourcen bleiben während ihrer Nutzung gebunden.

Bei Materialmangel wird die verpasste Bearbeitungsmöglichkeit protokolliert. Es entsteht dadurch **nicht automatisch ein vor der Station wartendes Werkstück**. Eine verspätete Lieferung muss Montagebeginn und Montageabschluss tatsächlich beeinflussen können. Laufende Vorgängerarbeit und eine belegte Station sind als andere Verzögerungsursachen zu unterscheiden.

Übergabeplätze haben endliche Kapazitäten. Gegebenenfalls vorgegebene Sperrfenster ergänzen diese Grenzen. Lade- und Parkregeln bleiben vorgegeben oder werden ausdrücklich ausgeblendet. Ein zeitweiliger Fahrzeugentzug darf nur im freien Zustand beginnen.

### Ereignisse und Ausführung

Neu geplant wird bei Lieferbereitschaft, Fahrzeugfreigabe sowie relevanten Änderungen von Produktionsbedarf oder Verfügbarkeit, jeweils mit dem dann bekannten Zustand. Beauftragte Transporte bleiben bindend.

Planung, Simulation und Ergebnisprüfung müssen getrennt aufrufbar sein. Die Simulation ermittelt tatsächliche Wartezeiten, Zustandsänderungen und Abschlüsse; sie übernimmt keine geplanten Fertigstellungen als Simulationsergebnis.

Zeitangaben erfolgen in Sekunden. Für gleichzeitige Ereignisse werden eindeutige Regeln festgelegt. Das Ereignisprotokoll enthält Zeit, Ereignis, Identität, Ressource und Zustandsänderung und stellt insbesondere Lieferungen, Werkstückankünfte, Weiterfahrten und Montage gegenüber. Eine Animation ist nicht erforderlich.

Endkriterium und maximale Laufzeit werden vorab definiert. Offene Arbeit, ihr Zustand und Stillstände ohne Fortschritt werden berichtet. Unzulässige Doppelbindungen werden nicht stillschweigend repariert.

## Unabhängige Prüfungen

Die Ergebnisprüfung soll unabhängig vom Planer und getrennt von der Simulation folgende Regeln kontrollieren:

- Mengenbilanz und nachvollziehbarer Komponentenverbrauch.
- Vollständigkeit der Materialsätze und Einhaltung zulässiger Boxinhalte.
- Technische Vorgängerfolge vor Montagebeginn.
- Ressourcen- und Übergabekapazitäten sowie Verfügbarkeitsgrenzen.
- Eindeutige Aufgaben- und Fahrzeugbindung ohne Doppelzuordnung.
- Einhaltung bindender Transporte und Zustandsübergänge einschließlich Weiterfahrt und Wiederkehr.

Absichtlich fehlerhafte Ergebnisse müssen zeigen, dass die Prüfungen Verstöße erkennen. Die Angemessenheit der Modellregeln wird anhand der MES-Unterlagen und bestätigten Anlagenabläufe begründet.

## Vergleichsversuche und Sensitivität

| Versuch | Anforderung |
| --- | --- |
| Basisfall | Gleichmäßiger Produktionsbedarf |
| Stressfall 1 | Gleichzeitig versorgungsbedürftige Stationen mit unterschiedlichen bevorstehenden Bearbeitungsmöglichkeiten |
| Stressfall 2 | Zeitweiliger Fahrzeugentzug; Entzug nur eines freien Fahrzeugs |
| Sensitivitätsanalyse | Unsichere Fahrdauern oder Werkstückankunftszeiten; Bezug zu einer wesentlichen Datenunsicherheit oder Bereinigungsentscheidung der Datenanalyse |

Innerhalb jedes Vergleichs bleiben Eingangsdaten, Abläufe und Ressourcen gleich; geändert werden nur die Entscheidungsregel und ausdrücklich ausgewiesene Parameter. Parameterwahl und abschließende Prüfung erfolgen auf getrennten Szenarien.

Der Hauptvergleich verwendet feste Dauern. Zufällige Dauern sind optional. Werden sie eingesetzt, sind Verteilungen zu belegen oder als Szenarioannahmen zu kennzeichnen; mehrere Wiederholungen und Unsicherheitsangaben sind erforderlich. Die Regeln werden dann mit denselben vorab erzeugten Eingangs- und Dauerverläufen verglichen.

## Kennzahlen und Auswertung

| Bereich | Kennzahlen bzw. Nachweise |
| --- | --- |
| Produktionswirkung | Materialbedingt verpasste Bearbeitungsmöglichkeiten; Verzögerungen von Montagebeginn und Montageabschluss |
| Erledigungsstand | Erledigte und offene Montagevorgänge einschließlich Zustand offener Einheiten |
| Transportaufwand | Leerfahrtdauer, Transportwartezeiten und Fahrzeugbelegung |
| Stationswirkung | Tatsächliche materialbedingte Stationsstillstände, gesondert ausgewiesen |
| Nachvollziehbarkeit | Gemeinsames Zeitprotokoll von Lieferung, Werkstückankunft, Weiterfahrt und Montage |

Reguläres Warten, verpasste Bearbeitungsmöglichkeiten und Verletzungen fester Plantermine werden unterschieden. Verzögerungen werden mit Ursache ausgewiesen. Werkstückverzögerungen sind nicht mit tatsächlichem Stationsstillstand gleichzusetzen. Definitionen, Bezugspunkte und Auswertungszeitraum der Kennzahlen werden dokumentiert.

Eine Verbesserung im Modell belegt keine Verbesserung der realen Anlage. Auch ein Ergebnis ohne nachgewiesene Verbesserung kann bei sauberem Vorgehen methodisch überzeugend sein.

## Meilensteine

Die Aufgabenstellung sieht acht Projektwochen vor. Die Abschlusspräsentation findet am 16.12.2026 statt. Die Fertigstellung ist für Anfang Januar 2027 vorgesehen.

| Zeitpunkt | Geplanter Zwischenstand |
| --- | --- |
| Ende Woche 2 | Erste Datenqualitätsanalyse, Modellabgrenzung, Parameterherkunft und Arbeitsplan; gemeinsamer Aufwandsabgleich und verbindliche Umfangsbestätigung |
| Ende Woche 4 | Lauffähiger Referenzplaner mit Simulation und Ereignisprotokoll |
| Wochen 5–8 | Eigene Verbesserung, Vergleichsversuche, Sensitivitätsanalyse, Ergebnisprüfung und Ausarbeitung |

Erkenntnisse aus Prüfung und Auswertung können erneute Datenanalysen oder Modelländerungen erfordern. Solche Überarbeitungen werden dokumentiert und begründet.

## Vorgesehene Abgaben

- **Hausarbeit:** Datenqualitätsanalyse, Entscheidungsmodell mit Definition aller Größen, begründete Verfahren, Simulationsmodell, Ergebnisse und Handlungsempfehlung einschließlich Gültigkeitsbedingungen.
- **Lauffähiger Python-Code:** Planung, SimPy-Simulation und unabhängige Prüfung mit dokumentierten Ein- und Ausgaben, Abhängigkeiten und Beispielaufruf.
- **Reproduzierbare Nachweise:** Datenherkunft und Aufbereitung, Befundregister, Parameter, Ereignisprotokolle, Basis- und Stressvergleiche sowie Sensitivitätsanalyse.

Für die Abgabe werden die geprüften Datenbefunde, die lauffähigen Module und die Versuchsergebnisse zusammengeführt.
