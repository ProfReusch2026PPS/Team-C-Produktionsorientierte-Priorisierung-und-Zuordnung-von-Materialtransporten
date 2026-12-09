# Parameter und Testdaten (Arbeitspaket A, Stand 07.12.2026)

Diese Seite erklärt, woher die Simulationsparameter und Testdatensätze kommen und welche Entscheidungen dabei getroffen wurden. Herkunftstypen wie im README: **MES-Wert, Ableitung, Beobachtung, Szenarioannahme**.

## Dateien

| Datei | Inhalt | Erzeugt mit |
|---|---|---|
| `ergebnisse/parametertabelle.csv` | Simulationsparameter mit Median, Q1–Q3, n, Herkunft, Quelle, Bereinigung | `python -m src.parameter <letzter Snapshot .sql>` |
| `data/testdaten/konkurrenz_2rass/` | Testdatensatz für M2: 2 Robotinos, 2 konkurrierende Stationen, Handrechnung im README | `python -m src.testdatensatz` |
| `data/testdaten/testlauf_2026-11-09/` | Testlauf 09.11. aus dem MES (Datenbasis und Ist-Referenz) | `python -m src.testdatensatz <letzter Snapshot .sql>` |
| `ergebnisse/befundregister_snapshots_2026-11-09.csv` | Datenbefunde inkl. aller Annahmen dieser Seite | `python -m src.datenqualitaet_snapshots <Snapshot-Ordner> --schreiben` |
| `ergebnisse/lieferzeit_proxy_kommissionierauftraege.csv` | Box fertig → Box an Station gebucht, 229 Kommissionieraufträge | wie Befundregister |
| `ergebnisse/uebergangszeiten_stationen.csv` | Übergangszeit zwischen benachbarten Stationen (A10) | wie Befundregister |
| `ergebnisse/verknuepfung_lieferungen_2026-11-09.csv` | Lieferung → Auftrag → Position → Schritt → Boxposition → Station | wie Befundregister |

Zusammenfassung der Datenqualitätsanalyse: [`docs/datenqualitaet.md`](datenqualitaet.md).

**Reihenfolge beim Neuerzeugen:** siehe `CODE.md`, Abschnitt „Reihenfolge für Arbeitspaket A“. Wichtig: erst `src.datenqualitaet_snapshots` (erzeugt den Proxy), dann `src.parameter`, dann `src.testdatensatz` (der Konkurrenzfall liest die Montagedauern aus der Parametertabelle).

Datengrundlage ist der letzte MES-Snapshot vom 09.11.2026, 15:57 Uhr (`tblfinstep` enthält alle Durchläufe 06/2025–11/2026). Neuere Daten liegen nicht vor, die Live-Datenbank war aus VPN und Hochschul-WLAN nicht erreichbar.

## Entscheidungen

**Montagedauern nur für das Produkt WPNo 1000.** An RASS1 streuten die Montagedauern stark (Q3 187 s). Ursache waren vor allem andere Arbeitsplanvarianten, z. B. WPNo 1002 mit langen Lücken zwischen den Schritten (Median rund 49 min je Werkstück). Ausgewertet wird daher nur WPNo 1000, das Produkt des Testlaufs (86–87 Durchläufe je Station). Ergebnis: RASS1 136 s (Q1–Q3 134–156 s), RASS2 121 s, RASS3 63 s. Darin enthalten sind 2 / 2 / 1 Positionen, die im MES mit Status 99 („Error“) abgeschlossen wurden (Befundregister). Sie wurden alle **erst nach der jeweiligen Montage** abgebrochen (Aufträge 8913 beim Funktionstest, 9034 beim Kamera-Check); ihre Montagedauern sind daher gültig und bleiben enthalten. Der dritte Abbruch bei WPNo 1000 (9093) geschah mitten in der Montage an RASS1 und zählt ohnehin nicht als vollständiger Durchlauf.

**Median statt Mittelwert.** Auch bei WPNo 1000 gibt es einzelne sehr lange Schritte (z. B. ONo 8604 Pos 2: 1282 s an RASS1), vermutlich Störungen. Ihre Ursache ist im MES nicht protokolliert, deshalb werden sie nicht herausgefiltert. Der Median ist dagegen robust. Q3 kann als obere Variante in der Sensitivitätsanalyse dienen.

**Fahrzeiten sind eine Szenarioannahme.** `TransportTime` ist im MES überall 0. Verwendet wird der Median der Zeit „Box fertig kommissioniert → Box an Station gebucht“ aus 229 Kommissionieraufträgen: PICKSORT → RASS1/2/3 = 123/132/141 s, symmetrisch auch als Leerfahrt. Darin stecken Warten auf ein Fahrzeug und Übergabe, die reine Fahrt ist also eher kürzer. Für die Sensitivitätsanalyse: Q1/Median und Q3/Median über alle Stationen (102/131 und 171/131) als Faktoren auf die Mediane je Station (`docs/sensitivitaetsszenarien.md`, PR #6). Q1 ist keine Untergrenze der reinen Fahrt. Be- und Entladen = 0 s, weil in der Fahrzeit enthalten. Hinweis: Der Proxy misst bis zur *letzten* Buchung einer Box, der Testlauf-Datensatz bis zur *ersten*; das macht je Box höchstens 4 s aus.

**Robotinos und Boxplätze.** Stammdaten: 6 Robotinos (20–25), 2 Boxplätze je RASS (`tblbuffer`, Rows × Columns). Am 09.11. haben nur 24 und 25 laufend Statusmeldungen geschickt (20–23 nur eine Meldung um 11:33 Uhr, alles 0). Beides sind **Ableitungen**, keine Beobachtungen im Labor.

> **⚠ ANNAHME · 2 aktive Robotinos, 2 Boxplätze je RASS.** Vom Team am 25.11.2026 als plausibel bzw. korrekt bewertet. Eine Teambewertung ist keine Laborbestätigung; im Labor bestätigt ist beides nicht.

**Kommissionierzeit.** 23 s je Position ist die reine Bearbeitungszeit. Zwischen den Positionen liegen Wartezeiten, z. B. Auftrag 9177: 6 Positionen, Summe 139 s (25 + 23 + 23 + 23 + 23 + 22), Spanne 319 s. Der Wert 23 s ist ein Median der Ist-Dauern, also eine Ableitung, kein einzelner MES-Wert. Für die Lieferbereitschaft ist deshalb `anlage_bis_box_bereit` (Median 413 s) der passendere Wert. ⚠ ANNAHME dabei: `tblfinorder.PlannedStart` wird als Anlagezeitpunkt des Kommissionierauftrags gelesen. Laut MES-Doku („Datenbank Inhalte.xlsx“, Blatt Auftragsdaten) ist das Feld der „geplante Start“; dass er bei Kommissionieraufträgen dem Anlagezeitpunkt entspricht, ist nicht dokumentiert (`docs/datenwoerterbuch.md`, tblfinorder).

**Satzzuordnung.** Jede Lieferung trägt in `lieferungen.csv` die Spalte `saetze`: für welche Werkstücke die Box je einen vollständigen Satz enthält. Im Testlauf enthält jede der drei Boxen Sätze für 9176.1, 9178.1 und 9178.2, also aus **zwei Produktionsaufträgen**; die Box gehört zum **Kommissionierauftrag** (Spalte `kommissionierauftrag`). Belegt über `tblfinstepparameter` (Parameter 2 = Boxposition) und für RASS2 zusätzlich über `tblboxpos` (`ergebnisse/verknuepfung_lieferungen_2026-11-09.csv`). Im Konkurrenzfall ist die Zuordnung eine Szenarioannahme (Spalte `produktionsauftrag`).

**Lade- und Parkregeln.** Die Aufgabenstellung S. 5 verlangt, sie festzulegen oder ausdrücklich auszublenden.

> **⚠ ANNAHME · Lade- und Parkregeln sind im Modell ausgeblendet.** Begründung: Im MES gibt es keine Lade- oder Parkdaten (`tblmachinereport` enthält nur Betriebsart, Busy und Fehler; `tblagvdocked` hat keine Zuordnung, `ResourceId` überall 0). Ein freies Fahrzeug ist im Modell sofort verfügbar, außer beim Entzug in Stressfall 2. Folge: Die Fahrzeugverfügbarkeit wird eher überschätzt.

**Konkurrenzfall.** Im MES gibt es keinen Fall, in dem zwei Stationen gleichzeitig auf ein Fahrzeug warten (am 09.11. kamen die Lieferungen nacheinander). Bereitstellungs- und Ankunftszeiten in `konkurrenz_2rass` sind deshalb gesetzt (Szenarioannahme), die Dauern stammen aus der Parametertabelle. Ergebnisse dieses Falls sind ein Modelltest, keine Aussage über die reale Anlage. Der Vorteil einer produktionsorientierten Regel zeigt sich hier nur, wenn sie ein freies Fahrzeug kurz zurückhalten darf, statt sofort den Vorrat L2 zu fahren. **Ob das zulässig ist, muss das Team noch festlegen** (Regeldesign, Arbeitspaket B).

## Nicht abgedeckt

- Transporte Boxlager (ASRS20) → PICKSORT und Quellboxen: im MES nicht als Ereignis protokolliert, daher nicht enthalten.
- Welcher Robotino welche Box gefahren hat, lässt sich nicht rekonstruieren.
- Bandzeiten zwischen den Stationen: nur für die drei Abschnitte ohne Materialwartezeit ableitbar (RASS1 → Messen, RASS2 → Kamera, RASS3 → Funktionstest, Median 14–15 s; `ergebnisse/uebergangszeiten_stationen.csv`). Die übrigen Zeitstempel enthalten Wartezeiten.
- Satzzuordnung historischer Kommissionieraufträge: Boxinhalte gibt es nur als Momentaufnahme in den Snapshots, verknüpft ist nur der Testlauf (Befundregister).
