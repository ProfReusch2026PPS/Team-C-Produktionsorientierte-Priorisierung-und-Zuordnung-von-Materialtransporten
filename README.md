# Team C: Produktionsorientierte Priorisierung und Zuordnung von Materialtransporten

## Team

Die Aufgabenverteilung wurde am 19.11.2026 im Team abgestimmt.

| Arbeitspaket | Verantwortlich | Aufgaben |
| --- | --- | --- |
| A · MES-Daten und unabhängige Prüfung | **Viola Fürer** | MES-Daten aufbereiten, Datenlücken dokumentieren und Simulationsergebnisse unabhängig prüfen. |
| B · Transportregeln und Auswertung | **Orkun Yavas** | Die drei Zuordnungsregeln umsetzen, am Kleinstfall prüfen und die Versuchsergebnisse auswerten. |
| C · SimPy-Modell und Versuchsläufe | **Moritz Spieker** | Das SimPy-Modell und das Ereignisprotokoll erstellen sowie Basisfall, zwei Stressfälle und Sensitivitätsanalyse durchführen. |

### Arbeitspaket A – Stand 07.12.2026

Viola hat die Datenqualitätsanalyse der MES-Snapshots vom 09.11.2026 als Skript umgesetzt (`src/datenqualitaet_snapshots.py`). Das Befundregister enthält jetzt alle in der Aufgabenstellung verlangten Prüfarten, eine manuelle Stichprobe (Box 18) und die Verknüpfung Lieferung → Auftrag → Position → Schritt → Boxposition → Station für den Testlauf. Parametertabelle und Testdatensätze kennzeichnen Annahmen ausdrücklich; die Testdaten tragen jetzt die Satzzuordnung (`saetze`). Zusammenfassung: [`docs/datenqualitaet.md`](docs/datenqualitaet.md), Reihenfolge der Skripte: `CODE.md`, Abschnitt „Reihenfolge für Arbeitspaket A“.

Außerdem liegen vor: Boxinhalt, Verbrauch und Testannahmen zur Wiederkehr ([`docs/montage-rass2-boxinhalt-wiederkehr.md`](docs/montage-rass2-boxinhalt-wiederkehr.md)), Fahrzeitszenarien für die Sensitivitätsanalyse ([`docs/sensitivitaetsszenarien.md`](docs/sensitivitaetsszenarien.md)) und das Prüfprogramm P1–P12 ([`docs/pruefprogramm.md`](docs/pruefprogramm.md)). Den Gesamtbericht über alle Ereignisprotokolle schreibt `python -m src.pruefung_alle` nach [`ergebnisse/pruefbericht_alle.md`](ergebnisse/pruefbericht_alle.md). Rohdaten sind nicht im Repository, da die MES-Abzüge Passwörter enthalten. Was Moritz und Orkun dafür noch erledigen müssen, steht unter [Offene Fragen zu Schnittstellen und Anlagenregeln](#offene-fragen-zu-schnittstellen-und-anlagenregeln-stand-07122026).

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

Das angekündigte Referenzpaket soll Daten, Formate, Produktionsabschnitt, feste Umgebungsregeln und ein kleines SimPy-Grundgerüst bereitstellen. Konkrete Datenfelder, Parameter, Stationszahl und Anlagenregeln werden nach dessen Bereitstellung geprüft. Das fachliche Simulationsmodell entwickelt das Team selbst. Ergebnisse oder Code anderer Teams werden nicht benötigt.

## Arbeitsüberblick: Vom ersten Laborbesuch bis zur Abgabe

**Arbeitsstand vom 19.11.2026.** Abgehakt sind Grundlagen und Entwürfe, die in der Zwischenpräsentation dokumentiert oder in der Teamabstimmung beschlossen wurden. Die Zuordnung zu den Projektwochen richtet sich nach dem bestätigten Projektstart. Die Abschlusspräsentation findet am 16.12.2026 statt. Für die Fertigstellung ist Anfang Januar 2027 vorgesehen.

### 1. Vor dem Laborbesuch vorbereiten

- [x] Aufgabenstellung und Projektgrenze für Team C klären.
- [x] Die drei zu vergleichenden Transportregeln beschreiben und die Aufgabe von Chargenbildung und Auftragsfreigabe abgrenzen.
- [ ] Fragen aus der folgenden Laborcheckliste sammeln und priorisieren.
- [ ] Rollen für den Besuch verteilen: Ablauf beobachten, MES-/Datenfragen klären, Protokoll und offene Punkte festhalten. Die Zuordnung im Team erfolgt gemeinsam.
- [ ] Verfügbarkeit des Referenzpakets, Datenzugang und zulässige Dokumentation erfragen.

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
- [ ] Den Beispielablauf bis zur Verknüpfung von Lieferung, Materialsatz und Zielstation vervollständigen.
- [ ] Genaue Wiederkehrregel bei Materialmangel und Kapazitäten der Übergabeplätze fachlich bestätigen.
- [ ] Beobachtete Abläufe von Aussagen der betreuenden Person und eigenen Annahmen unterscheiden.
- [ ] Ungeklärte Regeln mit zuständiger Ansprechperson und nächstem Klärungsschritt festhalten.
- [ ] Referenzpaket, Projektfrist und Umfangsbestätigung ansprechen.
- [ ] Keine Änderungen an der produktiven Anlage vornehmen.

**Ergebnis:** Laborprotokoll mit Prozessskizze, Beispielablauf, bestätigten Regeln, verfügbaren Daten und offenen Fragen. Ein fehlender Materialfall muss nicht künstlich ausgelöst werden; die Anlagenlogik kann fachlich geklärt werden.

### 3. Nach dem Besuch: Daten und Modellgrenze festlegen

- [ ] Beobachtungen zeitnah gemeinsam abgleichen und Widersprüche klären.
- [ ] Referenzpaket prüfen, sobald es vorliegt; Beobachtungen mit den verbindlichen Projektregeln abgleichen.
- [ ] Datenwörterbuch erstellen: Objekt, Feld, Bedeutung, Einheit, Schlüssel, Zeitbezug und Quelle.
- [ ] Lieferung → Auftrag → Position → Arbeitsschritt → Materialsatz → Zielstation anhand eines Beispiels verknüpfen.
- [x] MES-Snapshots sichten und wesentliche Datenlücken erfassen. Dazu gehören fehlende belastbare Fahrzeiten und die fehlende historische Fahrzeugzuordnung.
- [x] Die fachliche Modellgrenze im Entwurf dokumentieren.
- [ ] Fahrzeiten durch Messwerte oder dokumentierte Szenarioannahmen festlegen.
- [x] Datenqualität mit ausführbaren Regeln und mindestens einer manuellen Stichprobe untersuchen.
- [x] Befunde mit Anzahl, Anteil, Beispiel, Behandlung und Modellfolge erfassen; Rohdaten unverändert lassen.
- [x] Parameterherkunft trennen: MES-Wert, Ableitung, Beobachtung oder Szenarioannahme.
- [ ] Modellgrenze, Kapazitäten, Ereignisse und Zustandsübergänge dokumentieren und den Umfang abstimmen.

**Ergebnis bis Ende Projektwoche 2:** Erste Datenqualitätsanalyse, abgestimmte Modellabgrenzung, Parameterübersicht und Arbeitsplan. Fehlende historische Fahrdaten werden als Datenlücke ausgewiesen.

### 4. Referenzplanung und Simulation aufbauen

- [x] Den Aufbau aus Planer, SimPy-Simulation mit Ereignisprotokoll und unabhängiger Prüfung skizzieren.
- [ ] Gemeinsame Ein- und Ausgaben für Planer, Simulation und unabhängige Prüfung definieren.
- [x] Referenz 1 umsetzen: Eingangsreihenfolge mit jeweils kürzester zulässiger Leerfahrtdauer. FIFO ist in `src/planer.py` umgesetzt; Übergabeschnittstelle und R1/R2-Prüffall: `src/fifo_orkun.py`.
- [x] Referenz 2 umsetzen: gemeinsame Zuordnung mit möglichst geringer gesamter Leerfahrtdauer (`regel_gesamt` in `src/planer.py`).
- [ ] SimPy-Modell mit mindestens zwei Fahrzeugen und mindestens zwei um Transporte konkurrierenden Stationen aufbauen; konkrete Stationszahl gemäß Referenzpaket.
- [ ] Transportkette, Fahrzeugpositionen, Übergabekapazitäten und Ressourcenbindung abbilden.
- [ ] Montagevoraussetzungen, Komponentenverbrauch sowie Weiterfahrt und Wiederkehr abbilden.
- [ ] Planung nur zu festgelegten Ereignissen und mit dem dann bekannten Zustand aufrufen.
- [ ] Ereignisprotokoll, Regeln für gleichzeitige Ereignisse, Endkriterium und maximale Laufzeit ergänzen.
- [ ] Einen kleinen Ablauf von Hand durchgehen und mit dem simulierten Zeitprotokoll vergleichen.

**Ergebnis bis Ende Projektwoche 4:** Lauffähiger Referenzplaner mit Simulation und Ereignisprotokoll gemäß Meilenstein. Beide Referenzregeln müssen spätestens für den abschließenden Vergleich verfügbar sein.

### 5. Unabhängige Prüfung und eigene Regel entwickeln

Die Prüfung wird bereits beim Aufbau der Referenzsimulation mitentwickelt.

- [ ] Mengenbilanz, Satzvollständigkeit, Vorgängerfolge, Kapazitäten und eindeutige Aufgaben-/Fahrzeugbindung unabhängig prüfen.
- [ ] Absichtlich fehlerhafte Ergebnisse erzeugen und nachweisen, dass die Prüfung Verstöße erkennt.
- [x] Einen ersten Entwurf der produktionsorientierten Regel erstellen. Vorrang haben Lieferungen, die voraussichtlich eine anstehende Montage ermöglichen.
- [x] Die produktionsorientierte Regel umsetzen und die Produktionswirkung am Beispiel prüfen (`regel_produktion`; Prüffälle in `src/produktion_orkun.py`).
- [x] Zielhierarchie, Gleichstände, Aging und bewusstes Zurückhalten dokumentieren (`docs/produktionsregel-orkun.md`).
- [x] Nur zum Entscheidungszeitpunkt bekannte Informationen verwenden; erwartete Zustandsfelder und Neuplanungsereignisse sind in `docs/produktionsregel-orkun.md` festgelegt.
- [ ] Für einen kleinen Fall alle zulässigen Alternativen vollständig enumerieren und das Verfahren daran bewerten.
- [ ] Einen nachvollziehbaren Fall zeigen, in dem eine verspätete Lieferung den Montageablauf tatsächlich verändert.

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
- [ ] Eine aus der Datenanalyse begründete Unsicherheit untersuchen, etwa Fahrdauern oder Werkstückankunftszeiten.
- [ ] Parameterwahl und abschließende Prüfung auf getrennten Szenarien durchführen.
- [ ] Verpasste Bearbeitungsmöglichkeiten, Montageverzögerungen, erledigte/offene Montagevorgänge, Leerfahrtdauer, Transportwartezeiten und Fahrzeugbelegung auswerten.
- [ ] Tatsächliche materialbedingte Stationsstillstände separat erfassen und Verzögerungsursachen begründen.
- [ ] Offene Arbeit und Zustände am Laufende sowie Stillstände ohne Fortschritt berichten.

**Ergebnis:** Reproduzierbare Basis- und Stressvergleiche, Sensitivitätsanalyse und begründete Aussage, unter welchen Bedingungen welche Regel vorteilhaft ist.

### 7. Abgabe fertigstellen

- [ ] Hausarbeit fortlaufend aus Datenbefunden, Modellentscheidungen und Versuchsergebnissen aufbauen.
- [ ] Datenherkunft, Aufbereitung, Parameter und alle wesentlichen Annahmen nachvollziehbar dokumentieren.
- [ ] Python-Code mit Abhängigkeiten, Ein-/Ausgaben und Beispielaufrufen beschreiben.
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

#### Offene Fragen zu Schnittstellen und Anlagenregeln (Stand 07.12.2026)

Was Arbeitspaket A von Moritz und Orkun noch braucht. Nur, was die Aufgabenstellung verlangt oder ohne das der Code bricht; alles andere passt die Prüfung selbst an.

**Schon erledigt** (Branch `moritz/simpy-modell-versuchslaeufe`, Szenario `t1`): Satzangabe in `lieferbereit` (`saetze=…`), Stationsnamen RASS1–RASS3, Ereignisse `werkstueck_ankunft`, `montage_start`, `komponente_verbraucht`, `montage_ende`. Das T1-Protokoll besteht die unabhängige Prüfung ohne Verstöße.

- [ ] **Moritz:** Verpasste Bearbeitung, Weiterfahrt und Wiederkehr bei Materialmangel protokollieren. *Warum:* Aufgabenstellung S. 5 („die ausgefallene Bearbeitungsmöglichkeit [wird] protokolliert und der Werkstückzustand nach der … Weiterfahr- und Wiederkehrregel fortgeschrieben“) und S. 7. *Nachlesen:* Namensvorschlag `bearbeitung_verpasst` (`grund=material|station_belegt|vorgaenger`) und `weiterfahrt` in [`docs/pruefprogramm.md`](docs/pruefprogramm.md), Abschnitt 3; andere Namen übernimmt die Prüfung. Umlaufzeit für RASS1 bis RASS3: 150 s, Spanne 150–195 s (`ergebnisse/parametertabelle.csv`, `umlaufzeit_RASS1_bis_RASS3`).
- [ ] **Moritz:** Fahrzeugentzug (T7) festlegen und dokumentieren. *Warum:* Aufgabenstellung S. 5 (Versuch „zeitweiser Fahrzeugentzug“, nur im freien Zustand). *Festgelegt am 08.12.2026 (⚠ ANNAHME bis zum Referenzpaket):* **T3** – bei gleicher Zeit zuerst `material_an_station`, dann `werkstueck_ankunft`; die Montage startet sofort (Aufgabenstellung S. 7: „eindeutige Regeln für gleichzeitige Ereignisse“). **T5** – bei vollem Übergabeplatz wartet der Robotino mit der Box an der Station und bleibt gebunden; `material_an_station` und `fahrzeug_frei` erst, wenn ein Platz frei ist; die Wartezeit zählt als Transportwartezeit (Aufgabenstellung S. 4: „Übergabekapazitäten und beauftragte Transporte bleiben bindend“). Ein Platz wird frei, sobald der letzte Satz der Box verbraucht ist; die Abholung der leeren Box wird nicht modelliert (Leerboxrückführung gehört zu Team A, Aufgabenstellung S. 2). Details und Beobachtung aus den Snapshots: [`docs/pruefprogramm.md`](docs/pruefprogramm.md), Abschnitt 5.
- [ ] **Moritz und Orkun:** Neuplanung auch bei Änderung des Produktionsbedarfs (z. B. Werkstückankunft) und welche Angaben `regel_produktion` als `zustand` braucht. *Warum:* Aufgabenstellung S. 5 (neu geplant wird „bei Lieferbereitschaft, Fahrzeugfreigabe und relevanten Änderungen des Produktionsbedarfs“) und S. 4 („Berücksichtigen Sie, ob eine Lieferung eine anstehende Bearbeitung ermöglicht oder zunächst Vorrat erhöht“). *Nachlesen:* Satzangabe `saetze` in `lieferungen.csv`, Bedarf in `werkstueckbedarf.csv` (`bedarf_ab`, `montage_dauer`).
- [ ] **Orkun:** Darf eine Regel ein freies Fahrzeug kurz zurückhalten, statt sofort eine Vorratslieferung zu fahren? *Warum:* Davon hängt ab, ob die eigene Regel im Konkurrenzfall besser sein kann, und ob der Dispatcher dafür einen weiteren Auslöser braucht.
- [ ] **Moritz und Orkun:** Trennung bestätigen: Parameterwahl nur im Konkurrenzfall (`PW-…`), abschließende Prüfung mit Basis- und Stressfällen (`AP-…`). *Warum:* Aufgabenstellung S. 7 („Parameterwahl und abschließende Prüfung erfolgen auf getrennten Szenarien“). *Nachlesen:* [`docs/sensitivitaetsszenarien.md`](docs/sensitivitaetsszenarien.md), Abschnitt 4.
- [x] Moritz erstellt die Eingabedateien für den Basisfall und beide Stressfälle. Mit Viola am 07.12.2026 vereinbart. Der Bearbeitungsstand steht unter M5 im [SimPy-Arbeitsplan](docs/simpy-arbeitsplan.md).
- [ ] **Labor/Lehrperson:** Referenzpaket mit Weiterfahr- und Wiederkehrregel und Montageprioritäten (Aufgabenstellung S. 4–5) sowie Weg eines Werkstückträgers an Station 10 und Umlaufzeit oder Bandgeschwindigkeit. Außerdem: Wie viele volle Boxen kann eine RASS gleichzeitig aufnehmen? Die Snapshots deuten auf eine (zweiter Platz reserviert, danach mit der leeren Box belegt); das Modell rechnet bis zur Klärung mit 2 Plätzen. Bis dahin gelten die Testannahmen W1–W3 (Umlaufzeit 150–195 s). *Nachlesen:* [`docs/montage-rass2-boxinhalt-wiederkehr.md`](docs/montage-rass2-boxinhalt-wiederkehr.md), „Offene Punkte“.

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

Vorgesehen ist eine eigene ereignisdiskrete **SimPy-Simulation** mit mindestens zwei Fahrzeugen und den Montagestationen des vorgegebenen Produktionsabschnitts. Mindestens zwei Stationen konkurrieren um Transportkapazität; die konkrete Stationszahl folgt dem Referenzpaket.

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
