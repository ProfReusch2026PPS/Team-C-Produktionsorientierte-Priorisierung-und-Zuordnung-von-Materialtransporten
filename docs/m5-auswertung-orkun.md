# M5 – Vergleichende Auswertung der Transportregeln

Stand: 14.12.2026 · Auswertung: Orkun Yavas

## Datengrundlage und Kennzahlendefinition

Ausgewertet werden die vorhandenen Ereignisprotokolle der drei Regeln `fifo`, `gesamt` und `produktion` für Basisfall, Stressfall 1 und Stressfall 2 bei der Fahrzeitstufe `basis`. Violas `gegenpruefung_m5.csv` bewertet alle neun hier verwendeten Läufe mit Status `ok`; jeweils 6/6 Lieferungen und 18/18 Montagen werden genau einmal abgeschlossen.

Die Auswertung ist mit `python -m src.auswertung_orkun` reproduzierbar.

- **Montageverzögerung:** Summe aus `max(0, montage_start - bedarf_ab)` über alle Montagen.
- **Verpasste Bearbeitungen Material:** Anzahl `bearbeitung_verpasst` mit `grund=material`.
- **Verpasste Bearbeitungen Station:** Anzahl `bearbeitung_verpasst` mit `grund=station_belegt`.
- **Leerfahrt:** Zeit von `zuordnung` bis `ankunft_abholort`, summiert über Transporte.
- **Dispositionswartezeit:** Zeit von `lieferbereit` bis `zuordnung`, summiert über Lieferungen.
- **Übergabewartezeit:** protokollierte `transportwartezeit`.
- **Fahrzeugauslastung:** Summe der Bindungszeiten von Zuordnung bis Fahrzeugfreigabe / (2 Fahrzeuge × Zeit bis zum letzten Montageende). Beim Fahrzeugentzug ist die Kennzahl daher als Transportauslastung zu lesen; Entzugszeit zählt nicht als Transportbindung.

## Vergleich der Kennzahlen

| Szenario | Regel | Montageverzögerung [s] | verpasst Material | verpasst Station | Leerfahrt [s] | Dispositionswartezeit [s] | Übergabewartezeit [s] | Transportauslastung | letztes Montageende [s] |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Basisfall | FIFO | 1179 | 1 | 2 | 519 | 138 | 0 | 40,2 % | 1630 |
| Basisfall | Gesamt | 1179 | 1 | 2 | 519 | 138 | 0 | 40,2 % | 1630 |
| Basisfall | Produktion | 1179 | 1 | 2 | 519 | 138 | 0 | 40,2 % | 1630 |
| Stressfall 1 | FIFO | **0** | **0** | **0** | 519 | 132 | 0 | 44,3 % | **1480** |
| Stressfall 1 | Gesamt | 1458 | 1 | 5 | 519 | 141 | 0 | 40,2 % | 1630 |
| Stressfall 1 | Produktion | 1458 | 1 | 5 | 519 | **123** | 0 | 40,2 % | 1630 |
| Stressfall 2 | FIFO | 1629 | 2 | 4 | 519 | 465 | 0 | 36,8 % | 1780 |
| Stressfall 2 | Gesamt | 1629 | 2 | 4 | 519 | 465 | 0 | 36,8 % | 1780 |
| Stressfall 2 | Produktion | 1629 | 2 | 4 | 519 | 465 | 0 | 36,8 % | 1780 |

Alle Regeln schließen in allen drei Basis-Fahrzeitläufen 18 Montagen ab. Die Leerfahrtsumme beträgt in diesen Szenarien jeweils 519 s und es entsteht keine Wartezeit am Übergabeplatz.

## Bewertung

### Basisfall

Im Basisfall liefern alle drei Regeln exakt dieselben Kennzahlen. Für einen gleichmäßigeren Produktionsbedarf entsteht durch die komplexeren Regeln damit kein messbarer Vorteil gegenüber FIFO. Die Wahl der Regel ist hier für das Simulationsergebnis ohne Bedeutung.

### Stressfall 1 – konkurrierende Lieferungen

Stressfall 1 trennt die Regeln deutlich. FIFO beendet den Lauf bereits bei 1480 s und erzeugt weder eine materialbedingt verpasste Bearbeitung noch eine stationsbedingt verpasste Bearbeitung. Die Gesamtregel und die aktuelle Produktionsregel enden erst bei 1630 s. Beide verursachen eine materialbedingt verpasste Bearbeitung und fünf weitere verpasste Bearbeitungsmöglichkeiten durch belegte Stationen.

Die Produktionsregel reduziert gegenüber der Gesamtregel zwar die aufsummierte Dispositionswartezeit von 141 auf 123 s, dieser Vorteil kompensiert die Produktionsverzögerungen nicht. Nach der im Projekt festgelegten Zielhierarchie – Produktionswirkung vor Transportaufwand – ist FIFO in diesem Stressfall daher vorzuziehen.

Der Befund ist zugleich eine wichtige Grenze der aktuellen Produktionsregel: Ihre lokale Priorisierung nach dem nächsten bekannten Bedarf garantiert keinen besseren Gesamtablauf. In Stressfall 1 priorisiert sie bei t=180 L4 und L2; dadurch fehlt P1.1 bei seinem ersten RASS2-Besuch bei t=366 das Material. FIFO bringt L2 dagegen bereits bei t=312 an RASS2 und vermeidet diesen Ausfall vollständig.

### Stressfall 2 – Fahrzeugentzug

Beim zeitweisen Entzug von R24 sind die Ergebnisse aller drei Regeln identisch. Der Engpass wird hier durch die reduzierte Fahrzeugverfügbarkeit bestimmt und nicht durch die Auswahlregel. Gegenüber dem Basisfall steigen die Dispositionswartezeit und das letzte Montageende deutlich; zwei Bearbeitungsmöglichkeiten werden materialbedingt verpasst.

## Vollständige Enumeration bei t = 180 s in Stressfall 1

Zustand unmittelbar nach den drei Lieferbereitschaften bei t=180:

- freie Fahrzeuge: R24 an RASS1 und R25 an PICKSORT,
- wartende Lieferungen: L2 → RASS2, L3 → RASS3, L4 → RASS1,
- Leerfahrt R24 → PICKSORT = 123 s,
- Leerfahrt R25 → PICKSORT = 0 s.

Da zwei Fahrzeuge und drei Lieferungen vorliegen, werden zwei Lieferungen ausgewählt. Unter der im Testdatensatz geltenden Zulässigkeit aller Fahrzeug-Lieferungs-Paare ergeben sich genau sechs Zuordnungen:

| Nr. | R24 | R25 | nicht zugeordnet | Summe Leerfahrt [s] |
|---:|---|---|---|---:|
| 1 | L2 | L3 | L4 | 123 |
| 2 | L2 | L4 | L3 | 123 |
| 3 | L3 | L2 | L4 | 123 |
| 4 | L3 | L4 | L2 | 123 |
| 5 | L4 | L2 | L3 | 123 |
| 6 | L4 | L3 | L2 | 123 |

Alle sechs Alternativen besitzen dieselbe momentane Leerfahrtsumme. Die Leerfahrt allein kann an diesem Entscheidungspunkt deshalb nicht bestimmen, welche Alternative den besseren Produktionsablauf erzeugt.

Die tatsächlich protokollierten Entscheidungen sind:

- **FIFO:** R25 → L2 und R24 → L3; L4 bleibt zunächst offen. L2 erreicht RASS2 bei 312 s. Ergebnis des gesamten Laufs: 0 materialbedingt verpasste Bearbeitungen.
- **Gesamtregel:** R24 → L2 und R25 → L3; L4 bleibt zunächst offen. L2 erreicht RASS2 erst bei 435 s. P1.1 verpasst deshalb bei 366 s die Bearbeitung wegen Materialmangels.
- **Produktionsregel:** R25 → L4 und R24 → L2; L3 bleibt zunächst offen. L2 erreicht RASS2 ebenfalls erst bei 435 s. Auch hier verpasst P1.1 bei 366 s die Bearbeitung wegen Materialmangels.

Damit zeigt die vollständige Enumeration, dass bei identischen Leerfahrtkosten die Fahrzeug-Lieferungs-Kombination entscheidend sein kann: Nicht nur **welche Lieferung**, sondern auch **welches Fahrzeug** sie übernimmt, beeinflusst die Materialankunft und damit den Produktionsablauf.

## Handlungsempfehlung

Für die untersuchten und unabhängig geprüften Szenarien sollte **FIFO als robuste Referenz und als bevorzugte Regel für den vorliegenden Modellstand beibehalten werden**. Im Basisfall und beim Fahrzeugentzug entsteht durch die komplexeren Regeln kein Vorteil; im entscheidenden Konkurrenzfall liefert FIFO die beste Produktionswirkung der drei getesteten Verfahren.

Die gemeinsame Leerfahrtregel ist sinnvoll, wenn Transportaufwand das primäre Ziel ist. Im untersuchten Stressfall reicht die Minimierung der momentanen Leerfahrt jedoch nicht aus, weil mehrere Zuordnungen dieselben Leerfahrtkosten besitzen und unterschiedliche Produktionsfolgen erzeugen.

Die produktionsorientierte Regel ist fachlich weiterhin interessant, sollte in ihrer aktuellen Form aber **nicht als generell überlegen dargestellt werden**. Für eine Weiterentwicklung sollte die Bewertung einer Zuordnung die erwartete Materialankunft je konkretem Fahrzeug-Lieferungs-Paar stärker gegen die nächste nutzbare Bearbeitungsmöglichkeit prüfen und bei Gleichständen nicht nur lokal priorisieren. Anschließend müsste die geänderte Regel erneut auf getrennten Basis- und Stressfällen getestet werden.

Die Empfehlung gilt ausschließlich für die modellierten Szenarien und die dokumentierten Szenarioannahmen; sie ist keine allgemeine Aussage über die reale Anlage.
