# Datenqualitätsanalyse der MES-Snapshots (Arbeitspaket A, Stand 07.12.2026)

Zusammenfassung von Befunden, Grenzen und Modellfolgen. Alle Zahlen stammen aus dem Befundregister [`ergebnisse/befundregister_snapshots_2026-11-09.csv`](../ergebnisse/befundregister_snapshots_2026-11-09.csv), das [`src/datenqualitaet_snapshots.py`](../src/datenqualitaet_snapshots.py) reproduzierbar aus den Snapshots erzeugt. Ersetzt die erste Analyse `ergebnisse/erste_analyse_snapshots.md` (19.11.2026).

## 1. Datengrundlage

- **Sechs MES-Snapshots vom 09.11.2026** (15:16 bis 15:57 Uhr, Ordner `MES_database_snapschots`, nur lokal, da sie Passwörter enthalten). Der letzte Snapshot enthält in `tblfinstep` die ganze Historie (11.06.2025 bis 09.11.2026, 14 723 Schritte, 552 Aufträge, 1351 Positionen).
- **Testlauf 09.11.2026:** Produktionsaufträge 9176 (1 Werkstück) und 9178 (2 Werkstücke), Kommissionieraufträge 9177/9179/9180 für RASS1/RASS2/RASS3.
- **Live-Datenbank** war aus VPN und Hochschul-WLAN nicht erreichbar; neuere Daten liegen nicht vor.
- **Rohdaten bleiben unverändert.** Bereinigungen und Ausschlüsse geschehen nur in den Auswertungen und sind im Register je Zeile beschrieben.

## 2. Vorgehen

Das Register folgt der Aufgabenstellung S. 6: je Prüfregel geprüfte Datensätze, Anzahl und Anteil auffälliger Datensätze, Beispielreferenz, Behandlung und Modellfolge. Geprüft wird
1. **Zeit:** fehlende Zeitstempel, negative und überlange Dauern, Plandauern, Soll gegen Ist,
2. **Schlüssel und Status:** doppelte Schlüssel, Status ohne passende Zeitpunkte, Abbrüche,
3. **Referenzen und Verknüpfungen:** fehlende Referenzen, Mehrfachzählung, Reservierungen ohne Auftrag, Verknüpfung Lieferung → Auftrag → Position → Schritt → Boxposition → Station,
4. **Mengen:** Boxbelegung gegen Boxkapazität, Mengen in Pufferplätzen, Doppelzählung von Boxen,
5. **eine manuelle Stichprobe:** Box 18 (Lieferung L9179 an RASS2) über alle sechs Snapshots von Hand verfolgt (Auszüge A1–A9 in `docs/montage-rass2-boxinhalt-wiederkehr.md`, PR #5).

## 3. Wichtigste Befunde und ihre Modellfolge

| Befund | Umfang (Register) | Modellfolge |
|---|---|---|
| **Keine Fahrzeiten im MES** (`TransportTime` = 0) | 838 von 838 Schrittdefinitionen, 14 723 von 14 723 Schritten | Fahrzeiten sind Szenarioannahme aus dem Lieferzeit-Proxy; Gegenstand der Sensitivitätsanalyse |
| **Fahrzeug je Transport nicht erfasst** (`ResourceID` = Zielstation) | 791 von 791 Boxbuchungen | Fahrzeugzuordnung und -wege nicht rekonstruierbar |
| **Boxbuchung ist nur ein Ereignis** (Dauer 0 s) | 610 von 790 Buchungen mit Zeitstempel | keine Fahrtdauer messbar; Be- und Entladen in der Fahrzeit enthalten (Annahme) |
| **Planzeiten ohne Aussage** | Soll-Ist-Faktor > 3 bei 9 von 11 Operationen; Plandauer 0 s bei 9397 von 14 723 Schritten | Ist-Zeiten aus `tblfinstep` verwenden |
| **Fehlende Zeitstempel, Ausreißer** | 2645 Schritte ohne Start/End, 5 negative, 5 über 1 h | ausschließen bzw. als Ausreißer markieren; Median statt Mittelwert |
| **Arbeitsplanvarianten an RASS1** | 41 von 128 Montagedurchläufen nicht WPNo 1000 | nur WPNo 1000 verwenden |
| **Abgebrochene Positionen** (Status 99) | 16 von 1351, davon 3 bei WPNo 1000 (8913 beim Funktionstest, 9034 beim Kamera-Check, 9093 während der Montage an RASS1) | nicht als fertig zählen; Montagedauern bleiben gültig, weil die Abbrüche erst nach der jeweiligen Montage lagen (`docs/parameter-und-testdaten.md`); Abbrüche selbst sind im Modell nicht abgebildet (siehe Grenzen) |
| **Robotino-Statuslog lückenhaft** | 7 von 6109 Busy-Intervallen über 1 h (bis 3,9 Tage); 4 von 6 Robotinos am 09.11. ohne laufende Meldung | Status nur grob nutzbar; ⚠ 2 aktive Fahrzeuge als Annahme |
| **Box doppelt im Bestand** | 1 Fall: Box 11 um 15:57 im Boxlager und auf Robotino 24 (Eintrag von 15:50:55) | bei Bestandszählung den älteren Eintrag verwerfen |
| **Satzzuordnung nur am Testlauf belegbar** | L9179 vollständig; 5 von 9 Werkstück-Stations-Paaren ohne bestätigenden Snapshot; 226 von 229 historischen Kommissionieraufträgen nicht rekonstruierbar | Satzregeln nur am Testlauf belegt; `saetze` in den Testdaten aus Schrittparametern |

**Ohne Auffälligkeiten** (0 Treffer, als Nachweis im Register): doppelte Schlüssel in `tblfinstep`, `tblfinorder`, `tblfinorderpos`; Status 100 ohne End-Zeitpunkt; Schritte ohne Position, Positionen ohne Auftrag, unbekannte Ressourcen; Mehrfachzählung beim Verknüpfen; Reservierungen ohne Auftrag (46 geprüft); überfüllte Boxen; unplausible Mengen in Pufferplätzen.

## 4. Grenzen

- **Momentaufnahmen:** Boxinhalte, Pufferbelegung und Reservierungen gibt es nur zu sechs Zeitpunkten; Änderungen werden laut Readme der Snapshots nicht gespeichert. Bewegungen und Bestandsfolgen lassen sich nicht lückenlos rekonstruieren.
- **Ein Testlauf:** Satz- und Boxregeln sind an drei Lieferungen mit drei Werkstücken belegt, nicht an der Historie.
- **Bedeutung einzelner Felder nicht dokumentiert,** z. B. `tblfinorder.PlannedStart` als Anlagezeitpunkt (⚠ Annahme in der Parametertabelle).
- **Werkstückbewegungen nicht protokolliert:** `tblcarrier.LastResource` ist laut `Datenbank Inhalte.xlsx` vorgesehen, aber überall 0. Ob Werkstücke bei Materialmangel gewartet oder gekreist haben, ist aus den Daten nicht ablesbar.
- **Abbrüche nicht im Modell:** Werkstücke, die wegen eines Fehlers ausfallen (Status 99, 16 von 1351 Positionen), bildet das Simulationsmodell nicht ab. Alle simulierten Werkstücke werden fertig; Ausfälle und Nacharbeit bleiben außerhalb der Modellgrenze.
- **Teambewertung ist keine Laborbestätigung:** 2 aktive Robotinos und 2 Boxplätze je RASS sind im Labor nicht bestätigt.

## 5. Wo die Ergebnisse verwendet werden

| Ergebnis | Datei | verwendet in |
|---|---|---|
| Befundregister | `ergebnisse/befundregister_snapshots_2026-11-09.csv` | Hausarbeit, Präsentation |
| Lieferzeit-Proxy | `ergebnisse/lieferzeit_proxy_kommissionierauftraege.csv` | Parametertabelle (Fahrzeiten) |
| Übergangszeiten (A10) | `ergebnisse/uebergangszeiten_stationen.csv` | Umlaufzeit-Annahme W1 (PR #5); Prüfung von Referenzpaket A07 (Weg zur Folgestation, Verweildauer Messen und Kamera, [`docs/gegenpruefung-m5.md`](gegenpruefung-m5.md), Abschnitt 2) |
| Verknüpfung | `ergebnisse/verknuepfung_lieferungen_2026-11-09.csv` | Spalte `saetze` in den Testdaten |
| Parametertabelle | `ergebnisse/parametertabelle.csv` | Testdatensätze, Sensitivitätsszenarien, Simulation |

Reihenfolge zum Neuerzeugen: `CODE.md`, Abschnitt „Reihenfolge für Arbeitspaket A“.
