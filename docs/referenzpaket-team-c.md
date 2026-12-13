# Vorläufiges Referenzpaket für Team C

**Version 1.0 · 13.12.2026 · Modellstand [5d0cc14](https://github.com/ProfReusch2026PPS/Team-C-Produktionsorientierte-Priorisierung-und-Zuordnung-von-Materialtransporten/commit/5d0cc144e41e6685acbe839be9c519258675c094)**

Dieses Dokument legt die Arbeitsgrundlage für den Vergleich der Robotino-Zuordnungen fest. Das angekündigte Referenzpaket der Lehrenden steht dem Team nach aktuellem Kenntnisstand noch aus. Die hier gewählten Annahmen gelten für die Simulation. Die Bestätigung durch die Lehrenden steht aus.

Grundlage ist die Aufgabenstellung *Prüfungsprojekte: Operations Management in der IoT Factory* vom 30.10.2026, S. 1 und 4–7. **Vorgaben** folgen aus der Aufgabe. **Ableitungen** beruhen auf MES-Daten. **Annahmen** schließen dokumentierte Lücken. **Soll-Regeln** bezeichnen Festlegungen, deren Umsetzung oder Nachweis noch aussteht.

## 1. Was Team C entscheidet

Team C ordnet bereits kommissionierte, bereitstehende Lieferungen freien Robotinos zu. Produktionsfreigaben, Boxinhalte, Reservierungen, Liefermengen und Bereitstellungszeiten sind je Versuch fest. Begonnene Transporte bleiben gebunden. Die Regeln dürfen weder Aufträge umplanen noch Boxen neu zusammenstellen.

**A01 – Modellgrenze.** Wir verwenden den Arbeitsplan WPNo 1000 mit PICKSORT und drei Montagestationen in der Reihenfolge RASS1 → RASS2 → RASS3. Damit können drei Stationen um zwei Fahrzeuge konkurrieren. Die genaue Stationszahl ist eine Annahme bis zur Bestätigung des Produktionsabschnitts. Die Betrachtung endet für ein Werkstück mit dem Montageende an RASS3. Navigation, Kollisionsvermeidung und Ladungsbergung liegen außerhalb der Aufgabe. Lade- und Parkvorgänge sowie Leerboxrückführung sind ausgeblendet. Dadurch kann das Modell die Fahrzeugverfügbarkeit überschätzen.

## 2. Ressourcen, Material und Zeiten

Alle Zeiten sind Sekunden ab Simulationsbeginn. Der Hauptvergleich verwendet feste Dauern.

| Ziel | Bedarf je Werkstück | Montage, MES-Median | Fahrt ab PICKSORT, Annahme | Boxplätze |
|---|---|---:|---:|---:|
| RASS1 | 1 × 800 und 1 × 814 | 136 | 123 | 2 |
| RASS2 | 1 × 813 und 1 × 811 | 121 | 132 | 2 |
| RASS3 | 1 × 831 | 63 | 141 | 2 |

- **A02 – Fahrzeuge.** R24 und R25 starten frei an PICKSORT. Die Auswahl folgt den Statusmeldungen vom 09.11.2026. Die Startposition ist angenommen. Nach jeder Fahrt gilt die erreichte Position als Ausgangspunkt der nächsten Fahrt. Pro Fahrzeug ist eine Lieferung gleichzeitig zulässig.
- **A03 – Fahrzeiten.** Die Mediane zwischen Fertigstellung und Buchung einer Box enthalten auch mögliche Warte- und Übergabezeiten. Wir übertragen sie symmetrisch auf Last- und Leerfahrten. Be- und Entladung erhalten jeweils 0 s Zusatzzeit. Separat simulierte Wartezeiten können dadurch teilweise doppelt in die Gesamtdauer eingehen.
- **A04 – Materialbindung.** Eine Box bietet acht Komponentenplätze. Eine Montage benötigt alle reservierten Komponenten für dasselbe Werkstück an derselben Station aus einer zulässigen Box. Bei unvollständigem Satz erfolgt kein Teilverbrauch. Bei Montagebeginn werden alle Komponenten des Satzes genau einmal gebucht. Der absichtlich unvollständige Satz aus T6a ist ein Negativtest.
- **A05 – Übergabe.** Wir verwenden je RASS zwei gleichzeitig nutzbare Plätze gemäß Stammdaten. Drei beobachtete Fälle lassen auch nur eine gleichzeitig nutzbare volle Box plausibel erscheinen. Bei Vollbelegung bleibt der Robotino ab `ankunft_ziel` mit der Box gebunden. Frei werdende Plätze gehen in Reihenfolge der Platzanforderungen an wartende Fahrzeuge. Die Wartezeit endet mit der Platzzuweisung. Erst nach der Entladung folgen `material_an_station` und `fahrzeug_frei`.
- **A06 – Freigabe, Variante B.** Der Platz wird unmittelbar nach dem letzten `montage_ende` aus der Box mit `box_entnommen` frei. Die drei beobachteten Platzwechsel rund 5–6 s später reichen für eine feste Zusatzdauer nicht aus. Diese Festlegung aktualisiert die frühere Beschreibung im README. Im Test T5 wartet R24 von 50 bis 57 s, obwohl der Verbrauch schon bei 52 s gebucht wird.

Quellen und Begründungen siehe [Parametertabelle](../ergebnisse/parametertabelle.csv), [Boxinhalt und Wiederkehr](montage-rass2-boxinhalt-wiederkehr.md) und [Arbeitsplan mit Testprotokollen](simpy-arbeitsplan.md).

## 3. Werkstückweg und Montagepriorität

**A07 – Weg zur Folgestation.** Der erste Termin an RASS1 startet den Werkstückprozess. Weitere Bedarfstermine dienen der Planung. Die tatsächliche Ankunft an der Folgestation ergibt sich aus dem vorherigen Montageende plus 30 s. Zwischen RASS1 und RASS2 liegt Messen, zwischen RASS2 und RASS3 die Kamera. Wir rechnen je Strecke mit zwei Bandabschnitten zu 15 s und blenden eigene Bearbeitungszeiten an Messen und Kamera aus. Die gemessenen Übergänge von 387 s und 210 s enthalten Materialwartezeiten. Die 30 s sind daher eine Näherung. Beispiel aus dem Basisfall: P2.1 beendet RASS1 bei 1.026 s und erreicht RASS2 bei 1.056 s. [Übergangszeiten](../ergebnisse/uebergangszeiten_stationen.csv)

**A08 – Weiterfahrt und Wiederkehr (W1–W3).** Bei fehlendem Vorgängerabschluss, belegter Station oder fehlendem vollständigem Satz protokolliert das Modell `bearbeitung_verpasst` und `weiterfahrt`. Bei mehreren Ursachen gilt diese Reihenfolge für den Hauptgrund. Ein Werkstück wartet nicht vor der Station. Der nächste Besuch derselben Station erfolgt nach 150 s, auch wenn Material zwischenzeitlich eintrifft. Dann werden alle Voraussetzungen erneut geprüft. Während einer Montage kann dasselbe Werkstück keine andere Station erreichen.

Wir verwenden vorläufig den direkten Weg 10 → 11 mit zehn Abschnitten zu 15 s (W2a). Der alternative Weg 10 → 8 → 9 → 10 → 11 ergibt 13 Abschnitte und 195 s (W2b). Welche Route an Station 10 tatsächlich möglich ist, bleibt fachlich offen. Ein zusätzlicher Vergleich mit 195 s ist optional und separat von der Fahrzeitvariation auszuweisen. T2 verwendet absichtlich 20 s als isolierte Testvorgabe.

**A09 – Gleichzeitige Ereignisse.** Eine zum selben Zeitpunkt abgeschlossene Materialübergabe zählt für den Werkstückbesuch als rechtzeitig (T3). Pro RASS läuft höchstens eine Montage. Für konkurrierende Besuche gilt folgende **Modellannahme**, bis die Lehrenden die Montagepriorität vorgeben.

1. Zunächst Montageenden, Platzfreigaben und mögliche Materialübergaben desselben Zeitpunkts verarbeiten.
2. Unter den bearbeitbaren Werkstücken an derselben freien Station gewinnt der früheste ursprüngliche Bedarfstermin an dieser Station. Bei Gleichstand entscheidet die lexikografisch kleinere Werkstück-ID. Damit behält ein zurückkehrendes Werkstück seinen ursprünglichen Termin.
3. Übrige bearbeitbare Werkstücke fahren mit Grund `station_belegt` weiter. Bei bereits fehlenden Voraussetzungen ist die entsprechende Ursache zu protokollieren.

Die Priorität gilt für alle Transportregeln gleich. Der [A09-Test](../src/test_montageprioritaet.py) prüft beide Prozessreihenfolgen, unterschiedliche und gleiche Bedarfstermine, Wiederkehr und fehlendes Material. Fehlt im isolierten Test ein Plantermin, zählt die erste Ankunft. Ausführen mit `python -m unittest -v src.test_montageprioritaet`. T3 prüft zusätzlich die zeitgleiche Übergabe.

## 4. Zuordnung, Neuplanung und Laufende

**A10 – Informationsstand.** Die Planung kennt die feste Bedarfsliste, bereits bereitgemeldete Lieferungen, aktuelle Fahrzeugpositionen, verfügbare Sätze, Vorgängerabschlüsse und Stationsbelegung. Tatsächliche spätere Montageenden sind ihr unbekannt. Die Planzeiten sind Prognosen. Alle drei Regeln erhalten dieselben Eingaben. Die produktionsorientierte Regel verwendet zusätzlich den daraus gebildeten Produktionszustand.

| Regel | Entscheidung im aktuellen Planer |
|---|---|
| `fifo` | Älteste Bereitschaft, dann Lieferungs-ID. Kürzeste zulässige Leerfahrt, dann Fahrzeug-ID. |
| `gesamt` | Kleinste Summe der Leerfahrtdauern unter den betrachteten Paarungen. Der Planer begrenzt die Auswahl auf die sieben ältesten Kandidaten. Bei Gleichstand bleibt die erste Kombination der sortierten Enumeration. |
| `produktion` | Ab 600 s Wartezeit haben gealterte Lieferungen Vorrang. Danach zählen deckbarer Bedarf, früherer Bedarfstermin, erwartete Verspätung, Leerfahrtdauer und IDs. |

Der Planer unterstützt ein Zurückhalten für angekündigte Lieferungen innerhalb von 30 s. Der aktuelle Dispatcher übergibt keine solchen Ankündigungen. Die Vergleichsläufe verwenden daher keine Vorschau auf künftig bereit werdende Boxen. [Planer](../src/planer.py) · [Regelbeschreibung](produktionsregel-orkun.md)

**A11 – Neuplanung.** Lieferbereitschaft, Materialzugang, Fahrzeugfreigabe, Entzug und Rückkehr sowie Montagebeginn, Montageende und verpasste Bearbeitungen stoßen die Planung an. Der Dispatcher fasst Änderungen derselben Ereignisphase zusammen und entscheidet nach den Werkstückbesuchen, sofern freie Fahrzeuge und offene Lieferungen vorliegen. Bereits gebundene Transporte bleiben bestehen. Nach einer Weiterfahrt mit bekannter Umlaufzeit verwendet die Produktionsregel den nächsten Besuch als Bedarfstermin. Die ursprüngliche Priorität für A09 bleibt erhalten. [Tests](../src/test_neuplanung.py) mit `python -m unittest -v src.test_neuplanung`.

**A12 – Fahrzeugentzug.** Der Entzug hat bei Freigabe Vorrang vor einer neuen Zuordnung. Ist das Fahrzeug gebunden, beginnt die gesamte Sperrdauer erst nach der Übergabe. Es kehrt an seiner letzten Position zurück. T7 prüft diese Reihenfolge. Anforderung, Fahrzeug und Dauer werden für Stressfall 2 vor allen drei Läufen identisch festgelegt.

**A13 – Laufende.** Für die Auswertung endet der Produktionsauftrag mit der letzten erforderlichen Montage. Ein vollständiger Versuch verlangt zusätzlich alle Lieferungen übergeben, keine laufenden Transporte, Montagen oder Entzüge und keine ausstehende Wiederkehr. Die technische Obergrenze im aktuellen Simulator beträgt 10.000 s. Bei `env.run(until=10000)` werden reguläre Ereignisse genau an dieser Grenze nicht mehr verarbeitet. Die letzte tatsächliche Fertigstellung ist die Vergleichszeit.

Der [Laufbericht](../src/laufende.py) prüft den Basisfall gegen alle Soll-Montagen und Lieferungen. Leere Ereignisliste bei offener Arbeit bedeutet Stillstand. An der Zeitgrenze werden ausstehende Vorgänge getrennt ausgewiesen. Isolierte Modelltests gelten als Teilversuche. **Diagnoseannahme:** Drei aufeinanderfolgende verpasste Besuche desselben Werkstücks an derselben Station ohne Materialzugang, Montagestart oder Montageende im System markieren zwei erfolglose Umläufe. Die Warnung bleibt auch bei späterer Erholung sichtbar. Der Lauf kann bis zur Zeitgrenze fortgesetzt werden. [Tests](../src/test_laufende.py) mit `python -m unittest -v src.test_laufende`.

## 5. Eingaben und Nachweise

Die [Basisfalldaten](../data/testdaten/basisfall/) verwenden UTF-8, Semikolon als CSV-Trennzeichen und Sekunden ab Zeitnull.

| Datei | Für die Zuordnung und Prüfung relevante Felder |
|---|---|
| `fahrzeuge.csv` | Fahrzeug-ID, Ressourcen-ID und Startposition |
| `fahrzeiten.csv` | Von, nach, Sekunden und Quelle |
| `lieferungen.csv` | Lieferungs-ID, Produktionsauftrag, Bereitschaft, Abholort, Ziel, Positionenzahl und reservierte Werkstück-IDs |
| `werkstueckbedarf.csv` | Werkstück, Station, geplanter Bedarf, Montagedauer und Quelle |

Der Basisfall enthält zwei Aufträge mit je drei Werkstücken und insgesamt sechs Boxen. Die Werkstückankünfte an RASS1 beginnen bei 200 s und folgen alle 180 s. Die beiden Gruppen von je drei Boxen werden ab 0 bzw. 540 s im Abstand von 60 s bereit. Das sind Szenarioannahmen. Die Parameterwahl erfolgt getrennt am Konkurrenzfall. Die Regeln werden für den abschließenden Vergleich eingefroren.

**Reproduktion ab Projektwurzel mit aktivierter Python-Umgebung und SimPy** (PowerShell)

```powershell
foreach ($regel in 'fifo', 'gesamt', 'produktion') {
    python -m src.simulation --regel $regel --szenario basisfall
    python -m src.pruefung --protokoll "./ergebnisse/ereignisprotokoll_${regel}_basisfall.csv"
}
```

Der Aufruf erzeugt die Basisprotokolle erneut. Im Stand 5d0cc14 erreichen alle drei Regeln 18 Montageabschlüsse bis 1.630 s. Je Lauf entfallen eine verpasste Bearbeitung auf Materialmangel und zwei auf Stationsbelegung. P12 wird im Basisfall mangels Fahrzeugentzug nicht geprüft. [FIFO](../ergebnisse/ereignisprotokoll_fifo_basisfall.csv) · [Gemeinsame Zuordnung](../ergebnisse/ereignisprotokoll_gesamt_basisfall.csv) · [Produktionsregel](../ergebnisse/ereignisprotokoll_produktion_basisfall.csv)

## 6. Was vor der abschließenden Auswertung zu prüfen ist

| Gegenstand | Nachweis |
|---|---|
| Montagepriorität, Neuplanung und Laufende | A09, A11 und A13 bei Änderungen erneut testen. Die drei Basisläufe sind im A13-Test enthalten. |
| Stressfall 1 | Mehr gleichzeitig bereitstehende Lieferungen als freie Fahrzeuge, mindestens zwei Zielstationen und unterschiedliche bevorstehende Bearbeitungsmöglichkeiten. |
| Stressfall 2 | Zeitweiser Fahrzeugentzug mit dokumentiertem Anforderungszeitpunkt, tatsächlichem Beginn und Ende. |
| Fahrzeitsensitivität | RASS1/2/3 niedrig 96/103/110 s, Basis 123/132/141 s, hoch 161/172/184 s. Je Vergleich alle drei Regeln mit identischen Eingaben laufen lassen. [Herleitung](sensitivitaetsszenarien.md) |
| Unabhängige Prüfung und Auswertung | Mengen, Kapazitäten, Vorgänger, Bindungen und Wiederkehr prüfen. Verpasste Gelegenheiten nach Ursache, Verzögerungen von Beginn und Abschluss, offene Arbeit, Leerfahrtdauer, Transportwartezeit und Fahrzeugbelegung auswerten. Materialbedingten Stationsstillstand separat belegen. [Prüfprogramm](pruefprogramm.md) |

**Abgleich mit den Lehrenden:** Vorrangig Stationsumfang, Weg an Station 10, Umlaufzeit, Vorstau, Montagepriorität, Zahl gleichzeitig nutzbarer Boxplätze und Zwischenbearbeitungszeiten klären. Bei abweichenden Vorgaben die betroffenen A-Nummern, Quelle und Änderungsdatum festhalten. Modell, Prüfung und betroffene Vergleichsläufe gemeinsam aktualisieren. Änderungen der bestätigten Modellgrenze mit der Lehrperson abstimmen.
