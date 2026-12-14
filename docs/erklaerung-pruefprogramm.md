# Prüfprogramm und Gegenprüfung – kurz erklärt

Stand 14.12.2026 · Arbeitspaket A (Viola) · für Moritz und Orkun zur Vorbereitung der Abschlusspräsentation am 16.12.2026

## Worum es geht

Die Simulation ([`src/simulation.py`](../src/simulation.py)) schreibt jeden Lauf als Ereignisprotokoll. Das Prüfprogramm ([`src/pruefung.py`](../src/pruefung.py)) liest nur dieses Protokoll und rechnet nach, ob jede Anlagenregel eingehalten ist. Es nutzt weder den Planer noch die Simulation. Wenn die Simulation einen Fehler hat, kann sie ihn so nicht selbst „verstecken“.

Die Aufgabenstellung verlangt das ausdrücklich (S. 7): Die Ergebnisse sollen unabhängig geprüft werden, und das Prüfprogramm muss absichtlich fehlerhafte Fälle erkennen.

Es gibt drei Programme:

| Programm | Aufruf | Was es tut | Ergebnis |
| --- | --- | --- | --- |
| [`src/pruefung.py`](../src/pruefung.py) | `python -m src.pruefung --selbsttest` | prüft ein Protokoll gegen die Regeln P1–P12; der Selbsttest prüft das Prüfprogramm selbst | Bildschirmausgabe |
| [`src/pruefung_alle.py`](../src/pruefung_alle.py) | `python -m src.pruefung_alle` | ruft die Prüfung für alle 39 Protokolle in [`ergebnisse/`](../ergebnisse/) auf | [`ergebnisse/pruefbericht_alle.md`](../ergebnisse/pruefbericht_alle.md) und `.csv` |
| [`src/gegenpruefung_m5.py`](../src/gegenpruefung_m5.py) | `python -m src.gegenpruefung_m5` (mit `--selbsttest`: eingebaute Fehler) | zweite, getrennte Rechnung für die 27 M5-Läufe: Vollständigkeit, Mengen, Fahrzeiten, Entzug, Kennzahlen | [`ergebnisse/gegenpruefung_m5.csv`](../ergebnisse/gegenpruefung_m5.csv) |

Stand 14.12.2026: 30 Selbsttestfälle bestanden, 39 Protokolle ohne Verstoß, 27 M5-Läufe ohne Abweichung, 9 Selbsttestfälle der Gegenprüfung bestanden.

## Wie das Prüfprogramm arbeitet

`pruefe_bericht` in [`src/pruefung.py`](../src/pruefung.py) geht das Protokoll Ereignis für Ereignis in zeitlicher Reihenfolge durch und führt dabei einen eigenen Zustand der Anlage mit. Bei gleicher Zeit gilt die Reihenfolge im Protokoll.

Der eigene Zustand umfasst:

- welche Lieferung welchem Fahrzeug zugeordnet ist,
- welche Boxen auf welchem Übergabeplatz stehen und welche Sätze sie enthalten,
- welche Montage an welcher Station gerade läuft,
- welches Werkstück wann weitergefahren ist und wann es zurückkommen muss,
- welches Fahrzeug gerade entzogen ist.

Jedes neue Ereignis wird gegen diesen Zustand geprüft. Beispiel: Kommt `montage_start` für P1.1 an RASS2, prüft das Programm, ob P1.1 gerade an RASS2 angekommen ist, ob RASS1 für P1.1 fertig ist, ob die Station frei ist und ob eine Box mit einem vollständigen Satz für P1.1 dort steht. Jeder Verstoß wird mit Regel, Zeit und Grund notiert, zum Beispiel `P5: t=150 L1 an RASS1 entnommen, während die Montage von W1 aus dieser Box läuft`.

Am Ende meldet das Programm drei Dinge:

1. **Verstöße** gegen eine der Regeln P1–P12.
2. **Nicht prüfbar:** Regeln, für die das Protokoll die nötigen Ereignisse nicht enthält, zum Beispiel P12 ohne Fahrzeugentzug.
3. **Offen am Laufende:** Restmaterial in Boxen, laufende Montagen, nicht zurückgekehrte Werkstücke. Das ist kein Fehler, sondern ein Hinweis.

| Regel | Was geprüft wird |
| --- | --- |
| P1 | Jede Lieferung höchstens einmal zugeordnet |
| P2 | Kein Fahrzeug gleichzeitig an zwei Lieferungen gebunden |
| P3 | Material an der Station erst nach Zuordnung |
| P4 | Zuordnung erst nach Lieferbereitschaft |
| P5 | Höchstens 2 Boxen je Übergabeplatz; Box nicht entnehmen, solange eine Montage aus ihr läuft (A06) |
| P6 | Montage nur mit vollständigem, eigenem Satz in einer Box an der Station |
| P7 | Mengenbilanz: je Montage genau der Bedarf, je Box Zugang = Verbrauch + Rest |
| P8 | Reihenfolge RASS1 → RASS2 → RASS3; keine Ankunft an anderer Station während der eigenen Montage |
| P9 | Höchstens eine Montage gleichzeitig je Station |
| P10 | Montage nur bei Ankunft; verpasster Besuch nur mit zutreffendem Grund; Wiederkehr nach 150 s |
| P11 | Begonnene Transporte bleiben beim zugeordneten Fahrzeug, Lieferung an die richtige Station |
| P12 | Fahrzeugentzug nur im freien Zustand, während des Entzugs keine Zuordnung |

Die Fundstelle jeder Regel steht in [`docs/pruefprogramm.md`](pruefprogramm.md), Abschnitt „1. Regeln im Überblick“.

## Selbsttest

Der Selbsttest zeigt, dass das Prüfprogramm Verstöße wirklich erkennt. Er enthält 30 kleine, von Hand gebaute Protokolle: 7 korrekte Abläufe und 23 absichtlich fehlerhafte. Zu jedem Fall ist festgelegt, welche Regel anschlagen muss.

Ein Fall gilt nur als bestanden, wenn **genau** die erwarteten Regeln melden. Meldet die Prüfung bei einem korrekten Ablauf etwas, ist sie zu streng. Meldet sie bei einem fehlerhaften Fall nichts oder eine andere Regel, ist sie zu großzügig oder falsch.

Beispiele aus dem Selbsttest (`selbsttest` in [`src/pruefung.py`](../src/pruefung.py)):

| Fall | Was absichtlich falsch ist | erwartet |
| --- | --- | --- |
| Mehrfachzuordnung | dieselbe Lieferung bekommt ein zweites Fahrzeug | P1 |
| Box entnommen vor Montageende | Box L1 wird bei 150 s entnommen, die Montage daraus läuft bis 196 s | P5 |
| Montage mit unvollständigem Satz | in der Box fehlt ein Teil, trotzdem beginnt die Montage | P6 |
| Vorgänger nicht abgeschlossen | Werkstück kommt an RASS2 an, während RASS1 noch montiert | P8 |
| Station doppelt belegt | zwei Montagen gleichzeitig an RASS1 | P9 |
| Zuordnung während Entzug | ein entzogenes Fahrzeug bekommt eine Lieferung | P12 |

Die fehlerhaften Fälle lösen genau eine Regel aus. Nur „Lieferung an falsche Station“ löst bewusst zwei Regeln aus (P11 und P6), weil die falsch gelieferte Box an der richtigen Station fehlt.

Aufruf: `python -m src.pruefung --selbsttest`, die letzte Zeile lautet „30 Fälle. Selbsttest bestanden.“

## Sammelprüfung und Prüfbericht

`python -m src.pruefung_alle` prüft alle 39 Dateien `ereignisprotokoll_*.csv` in [`ergebnisse/`](../ergebnisse/) in einem Durchgang und schreibt [`ergebnisse/pruefbericht_alle.md`](../ergebnisse/pruefbericht_alle.md) und `.csv`. Stand 14.12.2026: 39 Protokolle, 0 mit Verstößen.

Der Bericht enthält je Protokoll eine Zeile: Regel, Szenario, Zahl der Ereignisse, Umlaufzeit, Status, Verstöße, nicht prüfbare Regeln und was am Laufende offen ist. Oben stehen Datum und Commit-Hash. So lässt sich zeigen, mit welchem Stand des Codes der Bericht erzeugt wurde.

Zwei Punkte, die man wissen sollte:

- **Sonderparameter:** Modelltest T2 nutzt absichtlich eine Umlaufzeit von 20 s statt 150 s. Das steht in [`data/pruefung_sonderparameter.csv`](../data/pruefung_sonderparameter.csv), damit T2 nicht fälschlich als Verstoß gegen P10 erscheint.
- **Nicht von Hand bearbeiten:** Der Bericht wird immer neu erzeugt, wenn sich Protokolle oder das Prüfprogramm ändern.

## Gegenprüfung der M5-Läufe

[`src/gegenpruefung_m5.py`](../src/gegenpruefung_m5.py) ist eine zweite, getrennte Rechnung für die 27 Läufe (3 Versuche × 3 Regeln × 3 Fahrzeitstufen). Sie nutzt weder [`src/pruefung.py`](../src/pruefung.py) noch Planer oder Simulation, sondern liest nur die Protokolle und die Eingabedaten in [`data/testdaten/`](../data/testdaten/). Ergebnis: 27 Läufe, 0 Abweichungen. Dass sie Fehler findet, zeigt `python -m src.gegenpruefung_m5 --selbsttest`: Es baut in eine Kopie eines echten Protokolls (Stressfall 2, FIFO, Basis) acht Fehler ein, zum Beispiel eine fehlende Komponente oder eine Zuordnung an R24 während des Entzugs, und jeder muss als Abweichung erscheinen.

Je Lauf prüft sie:

- alle 6 Lieferungen genau einmal zugeordnet und genau einmal an der Zielstation übergeben,
- alle 18 Werkstück-Stations-Paare genau einmal montiert, mit der Montagedauer aus `werkstueckbedarf.csv`,
- Mengenbilanz je Box: Zugang aus den reservierten Sätzen = Verbrauch + Rest, Rest 0,
- jede Last- und Leerfahrt so lang wie die Fahrzeit der Stufe (96/103/110, 123/132/141 oder 161/172/184 s),
- Wiederkehr 150 s nach jeder Weiterfahrt,
- in Stressfall 2: Entzug von R24 ab 180 s angefordert, Beginn erst nach Freigabe, Dauer 540 s, keine Zuordnung an R24 während des Entzugs,
- letztes Montageende und verpasste Besuche je Grund wie in [`ergebnisse/fahrzeitvergleich.csv`](../ergebnisse/fahrzeitvergleich.csv).

Die Befunde mit Fundstellen stehen in [`docs/gegenpruefung-m5.md`](gegenpruefung-m5.md). Die wichtigsten:

1. **Stressfall 2:** Der Entzug läuft 326–866 s (niedrig), 387–927 s (Basis) und 506–1.046 s (hoch), jeweils genau 540 s, bei allen drei Regeln.
2. **Stressfall 1:** FIFO endet bei 1.480 s, Gesamt und Produktion bei 1.630 s. Ursache: Bei 180 s schicken Gesamt und Produktion R24 mit L2 los, L2 ist erst bei 435 s an RASS2. P1.1 kommt bei 366 s an, verpasst wegen Material und kommt bei 516 s wieder. Danach trifft jedes weitere Werkstück an RASS2 auf eine belegte Station. Das sind fünf weitere verpasste Besuche, der Versatz von 150 s bleibt bis zum Ende. Bei 180 s haben alle Paarungen dieselbe Leerfahrtsumme von 123 s; die Gesamtregel entscheidet hier über die Gleichstandsregel.
3. **A07:** Im Modell dauert der Weg RASS2 → RASS3 30 s, in den MES-Daten mindestens 39 s, weil das Werkstück an der Kamera im Median 12 s verweilt ([`ergebnisse/uebergangszeiten_stationen.csv`](../ergebnisse/uebergangszeiten_stationen.csv)). Zwei materialbedingt verpasste Besuche an RASS3 liegen nur 2 und 8 s vor der Materialankunft. Mit 39 s Weg käme das Werkstück dort erst nach dem Material an; diese Ergebnisse hängen also an A07 (nicht nachgerechnet).

## Grenzen und Annahmen

Die Prüfung kann nur zeigen, dass die Protokolle die Regeln einhalten, die wir festgelegt haben. Ob diese Regeln die echte Anlage richtig abbilden, zeigt sie nicht.

Das Referenzpaket sind laut Prof. Reusch die MES-Snapshots vom 09.11.2026 (Aussage vom 12.12.2026, mündlich gegenüber einem Mitstudenten). Was die Snapshots offenlassen, hat das Team in [`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md) (A01–A13) festgelegt. Die wichtigsten Annahmen, an denen die Prüfung hängt:

| Annahme | Wert im Modell | Warum unsicher |
| --- | --- | --- |
| Wiederkehr nach Weiterfahrt (W1, A08) | 150 s | Weg an Station 10 ungeklärt, möglich sind 150 oder 195 s |
| Weg zur Folgestation (A07) | 30 s | MES-Daten: RASS1 → RASS2 mindestens 30 s, RASS2 → RASS3 mindestens 39 s |
| Boxplätze je RASS (A05) | 2 | drei beobachtete Fälle lassen auch nur eine volle Box plausibel erscheinen; in M5 wartet aber nie ein Fahrzeug am vollen Platz |
| Platzfreigabe (A06) | sofort nach letztem Montageende | beobachtet 5–6 s später |
| Bedarf RASS1 und RASS3 | 800 + 814 bzw. 831 je Werkstück | aus den Arbeitsschritten abgeleitet, nicht direkt im MES |

Weitere Grenzen:

- P5 prüft bei `box_entnommen` nur, ob gerade eine Montage aus der Box läuft, nicht, ob noch unverbrauchte Sätze darin sind.
- Zur gleichen Zeit verarbeitet die Prüfung Ereignisse in der Reihenfolge des Protokolls. `box_entnommen` muss also nach dem zugehörigen `montage_ende` stehen.
- Die SimPy-Modelltests (`python -m unittest discover -s src -t .`) brauchen SimPy und laufen nur, wo es installiert ist.

## Mögliche Rückfragen in der Präsentation

Jede Person im Team sollte diese Fragen kurz beantworten können.

| Frage | Kurze Antwort | Nachlesen |
| --- | --- | --- |
| Warum ist die Prüfung unabhängig? | Sie liest nur das Ereignisprotokoll und führt einen eigenen Zustand. Planer und Simulation ruft sie nicht auf. | [`src/pruefung.py`](../src/pruefung.py), Kopfkommentar |
| Woher wisst ihr, dass die Prüfung Fehler findet? | 23 absichtlich fehlerhafte Protokolle im Selbsttest; jedes löst genau die erwarteten Regeln aus. Dazu der Selbsttest der Gegenprüfung mit acht eingebauten Fehlern in einem echten M5-Protokoll, z. B. eine Zuordnung an R24 während des Entzugs. | [`docs/pruefprogramm.md`](pruefprogramm.md), Abschnitt 4; [`docs/gegenpruefung-m5.md`](gegenpruefung-m5.md), Abschnitt 3 |
| 0 Verstöße in 39 Protokollen – ist das nicht verdächtig? | Nein, solange die Prüfung nachweislich anschlägt: Beide Selbsttests bauen Fehler ein und erkennen jeden. 0 Verstöße heißt nur, dass die Simulation die festgelegten Regeln einhält, nicht, dass die Regeln die Anlage richtig abbilden. | Abschnitt „Grenzen und Annahmen“ oben |
| Spielt die Zahl der Boxplätze eine Rolle? | In den M5-Läufen nicht: Kein Fahrzeug muss an einem vollen Übergabeplatz warten. Die Grenze wirkt nur im Modelltest T5. Ob es bei nur einem Platz so bliebe, ist nicht gerechnet. | [`docs/gegenpruefung-m5.md`](gegenpruefung-m5.md), Abschnitt 3 |
| Was heißt „nicht prüfbar“? | Dem Protokoll fehlen die Ereignisse für diese Regel, z. B. P12 ohne Fahrzeugentzug. Das ist kein Verstoß. | [`ergebnisse/pruefbericht_alle.md`](../ergebnisse/pruefbericht_alle.md) |
| Warum ist FIFO in Stressfall 1 besser? | Gesamt und Produktion liefern L2 an RASS2 später (435 statt 312 s). P1.1 verpasst einmal, der Versatz von 150 s zieht sich durch alle Folgewerkstücke. Die Bewertung der Regeln macht Orkun. | [`docs/gegenpruefung-m5.md`](gegenpruefung-m5.md), Abschnitt 5 |
| Wie sicher sind die 150 s Wiederkehr? | Annahme W1 aus der Bandtopologie: 10 Abschnitte × 15 s. Je nach Weg an Station 10 könnten es 195 s sein; das ist offen. | [`docs/montage-rass2-boxinhalt-wiederkehr.md`](montage-rass2-boxinhalt-wiederkehr.md), Abschnitt 3 |
| Woher kommen die Fahrzeiten? | Mediane aus den MES-Daten (123/132/141 s), für die Sensitivität auf Q1 und Q3 skaliert (96–110 s und 161–184 s). | [`ergebnisse/parametertabelle.csv`](../ergebnisse/parametertabelle.csv) |
| Was ist das Referenzpaket? | Die MES-Snapshots vom 09.11.2026 (Prof. Reusch, 12.12.2026). Was sie offenlassen, hat das Team als Modellgrundlage festgelegt (A01–A13, Dokument `referenzpaket-team-c.md`). Die Regeln sollen zu den Laborbeobachtungen passen; eine Abweichung gibt es bei A07 (Weg zu RASS3); A05/A06 sind bestätigt, offen bleibt die Zahl der vollen Boxen je RASS. | [`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md); [`docs/gegenpruefung-m5.md`](gegenpruefung-m5.md), Abschnitt 2 |
| Was würde sich mit 39 s statt 30 s Weg zu RASS3 ändern? | Noch nicht gerechnet. Zwei verpasste Besuche an RASS3 lagen nur 2 und 8 s vor dem Material und könnten dann gelingen; Planung und Folgebesuche verschieben sich aber mit, deshalb zeigt es nur ein neuer Lauf. | [`docs/gegenpruefung-m5.md`](gegenpruefung-m5.md), Abschnitt 2 |
| Kann ich das selbst nachrechnen? | Ja: `python -m src.pruefung --selbsttest`, `python -m src.pruefung_alle`, `python -m src.gegenpruefung_m5` im Projektordner. | [`CODE.md`](../CODE.md) |
