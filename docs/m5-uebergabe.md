# Team C – Übergabe der M5-Versuchsläufe

Stand 13.12.2026 · Simulation und Versuchsläufe: Moritz Spieker

## Ergebnisse und Fundstellen

Die [Vergleichstabelle](../ergebnisse/fahrzeitvergleich.csv) enthält 27 Zeilen. Jede Zeile benennt ihr Ereignisprotokoll im Ordner `ergebnisse/`. Die neun Dateien ohne Fahrzeit-Suffix sind die Hauptläufe. 18 Varianten tragen den Zusatz `_niedrig` oder `_hoch`. Die Differenz in Sekunden bezieht sich jeweils auf die Basisfahrzeit derselben Regel im selben Szenario.

| Letztes Montageende bei Basisfahrzeit | FIFO | Gesamt | Produktion |
|---|---:|---:|---:|
| [Basisfall](../data/testdaten/basisfall/) | 1.630 s | 1.630 s | 1.630 s |
| [Stressfall 1](../data/testdaten/stressfall_1/) | 1.480 s | 1.630 s | 1.630 s |
| [Stressfall 2](../data/testdaten/stressfall_2/) | 1.780 s | 1.780 s | 1.780 s |

Alle 27 Läufe schließen je 18 Montagen ab. Die [Gesamtprüfung](../ergebnisse/pruefbericht_alle.md) umfasst außerdem zwölf Modell- und Referenzläufe. Bei den 39 Protokollen wurden keine Verstöße festgestellt. Einzelne Prüfregeln brauchen passende Ereignisse, etwa P12 einen Fahrzeugentzug. Offene Reste einzelner Teiltests sind im [CSV-Bericht](../ergebnisse/pruefbericht_alle.csv) separat ausgewiesen.

## Für Viola – unabhängige Gegenprüfung

- Die [Parameter](../ergebnisse/parametertabelle.csv), die [Fahrzeitstufen](../data/testdaten/sensitivitaet/szenarien.csv) und die [Modellannahmen im finalen Referenzpaket von Team C](referenzpaket-team-c.md) mit den Eingaben abgleichen. Der Werkstückweg von 30 s und die Wiederkehr nach 150 s sind Modellannahmen.
- Je Vergleich prüfen, ob alle sechs Lieferungen und alle 18 erwarteten Werkstück-Stations-Paare genau einmal abgeschlossen sind. Bei der Mengenbilanz die reservierten Sätze und die tatsächlichen Verbräuche vergleichen.
- Im zweiten Stressfall gilt die Anforderung für R24 ab 180 s. Die Sperre beginnt nach Freigabe und dauert 540 s. Bei niedrigen, mittleren und hohen Fahrzeiten sind die Zeitfenster 326–866 s, 387–927 s und 506–1.046 s. P12 und die tatsächliche Dauer separat kontrollieren.

## Für Orkun – Auswertung und Entscheidungsnachweis

- Die Tabelle zeigt das letzte Montageende und verpasste Gelegenheiten nach Ursache. Für die Bewertung nach Aufgabenstellung S. 5–7 zusätzlich Verzögerungen je Montagebeginn und -ende, erledigte und offene Arbeit, Leerfahrtdauer, Transportwartezeiten und Fahrzeugbelegung auswerten. Bezugszeitpunkt und Nenner dokumentieren. Eine mögliche Referenz für Montageverzögerungen ist ein Vergleichslauf mit rechtzeitig verfügbarem Material bei identischem Werkstückfluss und gleicher Stationskapazität.
- Wartezeit von Lieferbereitschaft bis Zuordnung und Wartezeit des gebundenen Robotinos am Übergabeplatz getrennt ausweisen. Leerfahrt je Transport von `zuordnung` bis `ankunft_abholort`, Bindung bis `fahrzeug_frei`. Entzugszeiten bei der Wahl der verfügbaren Fahrzeugzeit explizit berücksichtigen.
- Einen materialbedingten Stationsstillstand nur für ein belegbares Zeitintervall ansetzen. Ein verpasster Besuch kann einen Werkstückumlauf kosten, während die Station andere Werkstücke bearbeitet.
- Für den kleinen Fall nach S. 6 alle zulässigen Alternativen unter derselben Zielhierarchie vergleichen. Bei 180 s in Stressfall 1 stehen drei Lieferungen und zwei freie Fahrzeuge zur Verfügung. Bei vollständiger Zuordnung beider Fahrzeuge gibt es sechs Paarungen von je zwei Aufträgen. Begründen, ob Zurückhalten zulässig ist. Entscheidungshorizont und Folgeregel offenlegen. Die Minimierung der Leerfahrtsumme allein beantwortet die Frage nach der Produktionswirkung noch nicht.

## Zwei Beispiele für die Präsentation

1. **Stressfall 1, Basisfahrzeit.** FIFO schickt R25 mit L2 zu RASS2. Materialzugang bei 312 s, erster Besuch bei 366 s. Die anderen Regeln schicken R24 mit L2, Ankunft bei 435 s. Ein materialbedingt verpasster Besuch und fünf weitere wegen Stationsbelegung führen zu 150 s späterem Gesamtabschluss. Bei hohen Fahrzeiten liegen FIFO und Gesamt gleichauf.
2. **Stressfall 2, Basisfahrzeit.** P2.1 erreicht RASS3 bei 1.207 s, L6 bei 1.209 s. Der nächste Besuch erfolgt bei 1.357 s. Die zwei Sekunden Differenz kosten einen Umlauf. In allen drei Fahrzeitstufen endet der Versuch jeweils 150 s später als der zugehörige Basisfall.

Der [Versuchsplan](simpy-arbeitsplan.md) sieht eine getrennte Parameterwahl vor. Für die Abgabe den tatsächlichen Stand der Parameterwahl und die Versionsstände belegen. Die Ergebnisse gelten für den modellierten Abschnitt und die gewählten Eingangsdaten.

## Reproduktion ab Projektwurzel

Mit aktivierter Python-Umgebung und installierten Projektabhängigkeiten in PowerShell ausführen. Die neun Hauptläufe sind im Repository gespeichert. Der Fahrzeitvergleich prüft die neu simulierten Basisstufen gegen diese Dateien und erzeugt die übrigen Protokolle sowie die Tabelle erneut.

```powershell
python -m unittest discover -s src -t .
python -m src.pruefung --selbsttest
python -m src.fahrzeitvergleich
python -m src.pruefung_alle
```

Erwartet werden 16 Modelltests, 26 Selbsttestfälle, 27 Vergleichsläufe und 39 geprüfte Protokolle. Der Sammelbericht enthält Erstellungszeit und Git-Stand. Bei Abweichungen zuerst die jeweilige Protokolldatei und die eingestellte Fahrzeitstufe prüfen.
