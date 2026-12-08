# Arbeitspaket C · SimPy-Modell und Versuchsläufe

**Verantwortlich:** Moritz Spieker  
**Fester Termin:** Abschlusspräsentation am **16.12.2026**

Die Meilensteine folgen der fachlichen Reihenfolge. Die Checklisten zeigen, welche Ergebnisse und Nachweise jeweils vorliegen müssen.

## Meilensteine

- [x] **M1 · In SimPy einarbeiten.** Abgeschlossen am 24.11.2026. Die lokalen Läufe E1 und E2 zeigen Transportbeginn, Ankunft, Wartezeit und Fahrzeugfreigabe.
- [x] **M2 · Testdaten und Schnittstellen abstimmen.** Am 03.12.2026 im Konkurrenzfall nachgewiesen. Violas Datensatz liefert zwei Robotinos und zwei Stationen. Die Simulation übernimmt Orkuns Zuordnungen und schreibt Zeit in Sekunden, Ereignis, Identität, Ressource und Zustandsänderung ins CSV-Protokoll. Das Prüfprogramm konnte beide Protokolle einlesen.
- [x] **M3 · Ersten Projektablauf simulieren.** Die erste Referenzregel läuft von der Lieferbereitschaft über Zuordnung, Transport und Übergabe bis zum Montageende. Je ein protokollierter Lauf zeigt die rechtzeitige und die verspätete Lieferung (T1 und T2). Fahrzeugpositionen werden für nachfolgende Zuordnungen fortgeschrieben.
  - [x] Transportteil am 03.12.2026 geprüft. Lieferbereitschaft, Zuordnung, Leerfahrt vom aktuellen Standort, Materialzugang und Fahrzeugfreigabe sind für alle vier Lieferungen protokolliert.
  - [x] T1 und T2 am 07.12.2026 mit FIFO simuliert und mit 0 Verstößen geprüft. In T1 startete die Montage bei 20 s. In T2 fuhr das Werkstück bei 20 s weiter und begann die Montage bei seiner Rückkehr um 40 s. Die Umlaufdauer von 20 s ist eine Testvorgabe für T2. [T1-Protokoll](../ergebnisse/ereignisprotokoll_fifo_t1.csv) · [T2-Protokoll](../ergebnisse/ereignisprotokoll_fifo_t2.csv)
- [ ] **M4 · Alle drei Transportregeln integrieren und testen.** Orkuns Regeln sind über dieselbe Schnittstelle aufrufbar. Die Modelltests T3 bis T7 sind durchgeführt. Viola kann die Ereignisprotokolle mit ihrer getrennt aufrufbaren Prüfung kontrollieren.
  - [x] Beide Referenzregeln im Konkurrenzfall ausgeführt. Die letzte Lieferung erreichte RASS2 bei 388 s. Beide Läufe endeten mit 0 offenen Lieferungen und bestanden die Transportprüfung. [FIFO-Protokoll](../ergebnisse/ereignisprotokoll_fifo_konkurrenz.csv) · [Protokoll gemeinsame Zuordnung](../ergebnisse/ereignisprotokoll_gesamt_konkurrenz.csv)
  - [x] T3 am 08.12.2026 mit FIFO bestanden. Bei 20 s wurde L1 vor der Ankunft von P1.1 an RASS1 gebucht. Die Montage begann bei 20 s und endete bei 156 s. Beide Startreihenfolgen der Prozesse ergaben denselben Ablauf. Die Einzelprüfung meldete 0 Verstöße. [T3-Protokoll](../ergebnisse/ereignisprotokoll_fifo_t3.csv)
  - [x] T4 Fahrzeugbindung mit FIFO am 07.12.2026 geprüft. L1 und L2 waren bei 0 s bereit. R24 übernahm L2 bei 123 s unmittelbar nach der Freigabe aus L1. Bei 369 s waren beide Lieferungen abgeschlossen. Die Prüfung ergab 0 Verstöße. [T4-Protokoll](../ergebnisse/ereignisprotokoll_fifo_t4.csv)
  - [x] T5-Teiltest mit FIFO: Bei zwei belegten Plätzen blieb R24 von 50 bis zur vorgegebenen Freigabe bei 60 s gebunden. [T5-Protokoll](../ergebnisse/ereignisprotokoll_fifo_t5.csv)
  - [x] T6b mit FIFO: W1 verpasste RASS2 bei 30 s wegen des offenen Vorgängers. Nach Montageende an RASS1 bei 176 s startete die Montage an RASS2 bei 180 s. [T6b-Protokoll](../ergebnisse/ereignisprotokoll_fifo_t6b.csv)
  - [x] T7 mit FIFO: Entzug von R24 bei 50 s angefordert. Nach Lieferung von L1 bei 123 s begann die Sperre. Erst nach der Rückkehr bei 183 s wurde L2 zugeordnet. P12 geprüft, 0 Verstöße. [T7-Protokoll](../ergebnisse/ereignisprotokoll_fifo_t7.csv)
  - [ ] Automatische Platzfreigabe in T5 abstimmen und prüfen, T6a mit unvollständigem Materialsatz testen und die produktionsorientierte Regel integrieren.
- [ ] **M5 · Versuchsläufe abschließen und Präsentation vorbereiten.** Basisfall, beide Stressfälle und Sensitivitätsanalyse sind ausgeführt, geprüft und ausgewertet. Eingaben, Parameter und Protokolle stehen Viola zur Prüfung und Orkun zur Auswertung zur Verfügung. Ein kurzer Ablauf für die Präsentation zeigt die Wirkung einer Zuordnung auf die Montage.
  - [x] Am 07.12.2026 mit Viola vereinbart. Moritz erstellt die Eingabedateien für den Basisfall und beide Stressfälle.
  - [ ] Basisfall mit gleichmäßigem Produktionsbedarf erstellen.
  - [ ] Stressfall 1 mit gleichzeitigem, unterschiedlich dringendem Materialbedarf mehrerer Stationen erstellen.
  - [ ] Stressfall 2 mit zeitweisem Fahrzeugentzug erstellen. Anforderungszeitpunkt und Dauer festhalten. Der Entzug beginnt erst nach Freigabe des Robotinos.
  - [ ] Eingaben und Szenarioannahmen im Repo dokumentieren und für Violas Prüfung und Orkuns Auswertung bereitstellen.
- [ ] **M6 · Abschlusspräsentation am 16.12.2026.** Das Team stellt das Simulationsmodell, die Vergleichsergebnisse und die daraus abgeleitete Empfehlung vor.
- [ ] **M7 · Abgabe fertigstellen.** Ein Teammitglied kann die dokumentierten Versuchsläufe aus einem frischen Stand des Repos reproduzieren. Abhängigkeiten, Beispielaufrufe, Eingabedaten, Parameter und erwartete Ausgaben sind nachvollziehbar dokumentiert.

## Einarbeitung mit frei erfundenen Daten

Die lokalen Testläufe am 24.11.2026 verwendeten SimPy 4.1.2 und frei gewählte Zeiten. Ein Transport dauerte im Grundfall 42 s (10 s Leerfahrt, 12 s Beladen und 20 s Lastfahrt).

| Test | Aufbau | Beobachtung im Konsolenprotokoll |
| --- | --- | --- |
| **E1 · Simulationszeit** | Ein Robotino fährt bei 0 s los. | Das Beladen beginnt bei 10 s, die Lastfahrt bei 22 s. Die Box erreicht die Station bei 42 s. |
| **E2 · Warteschlange und Freigabe** | Ein Robotino bedient A, B und C nach FIFO. Die Aufträge sind bei 0 s, 15 s und 20 s bereit. | A fährt von 0 bis 42 s. B startet bei 42 s nach 27 s Wartezeit. C startet bei 84 s nach 64 s Wartezeit und kommt bei 126 s an. |

### Weitere Übungstests

| Versuch | Beobachtung |
| --- | --- |
| **FIFO und feste Priorität** | Bei gleicher Freigabe wie in E2 fährt mit Vorrang für C zuerst A, dann C und zuletzt B. C kommt bei 84 s an, unter FIFO bei 126 s. Wird C erst bei 41 s bereit, greift der Vorrang bei der Vergabe bei 42 s ebenfalls. Bei Freigabe von C bei 43 s fährt B bereits. C erreicht die Station dann erst bei 126 s. |
| **Zwei Robotinos** | A und B starten bei 0 s und 15 s. C wird bei 20 s bereit, wartet bis zur Freigabe des ersten Fahrzeugs bei 42 s und kommt bei 84 s an. |
| **Längere Beladung** | Mit einem Robotino, Vorrang für C und 20 s Beladezeit für C erreicht C die Station bei 92 s. Der angenommene Termin bei 90 s wird um 2 s verfehlt. B kommt bei 134 s an. |
| **Leerlauf** | Bei Freigaben von 0 s, 50 s und 100 s starten alle Aufträge sofort. Der Robotino ist von 42 bis 50 s und von 92 bis 100 s frei. Das ergibt 16 s Leerlauf und 126 s Belegung in 142 s Simulationszeit. |

## Projekttests für das SimPy-Modell

Die angegebenen Sekundenwerte dienen als Testeingaben. Für die Versuchsläufe werden bestätigte Anlagenregeln und dokumentierte Zeitparameter verwendet. Zu jedem Test werden der Szenarioaufruf, der relevante Protokollauszug und das Prüfergebnis festgehalten.

| Test | Aufbau | Erwartetes Ergebnis |
| --- | --- | --- |
| **T1 · Rechtzeitige Lieferung** | Der vollständige Materialsatz ist bei 15 s an Station 1. Das Werkstück kommt bei 20 s an. Die Station ist frei und die Vorgänger sind abgeschlossen. | Die Montage beginnt bei 20 s. Der Materialsatz wird genau einmal verbraucht. |
| **T2 · Verspätete Lieferung** | Wie T1, mit Materialankunft bei 25 s und einer Wiederkehr bei 40 s als Testvorgabe. | Bei 20 s werden eine verpasste Bearbeitungsmöglichkeit und die Weiterfahrt protokolliert. Bei 25 s findet kein Montagestart statt. Bei der Wiederkehr um 40 s startet die Montage, wenn ihre Voraussetzungen erfüllt sind. |
| **T3 · Gleichzeitige Ereignisse** | Werkstück und vollständiger Materialsatz kommen beide bei 20 s an. | Bei gleicher Zeit wird zuerst `material_an_station`, dann `werkstueck_ankunft` verarbeitet. Sind die übrigen Voraussetzungen erfüllt, startet die Montage bei 20 s. Auch bei anderer Startreihenfolge der Prozesse muss das Ergebnis gleich bleiben. |
| **T4 · Fahrzeugbindung** | Zwei Lieferungen werden gleichzeitig bereit, während nur ein Robotino frei ist. | Der Robotino übernimmt jeweils höchstens eine Lieferung. Die andere bleibt bis zur nächsten zulässigen Zuordnung verfügbar. |
| **T5 · Voller Übergabeplatz** | Ein Robotino erreicht einen vollständig belegten Übergabeplatz. | `ankunft_ziel` bei Ankunft. Bei zwei belegten Plätzen wartet der Robotino gebunden mit der Box. Die Wartezeit zählt als Transportwartezeit. Erst nach Platzfreigabe folgen Übergabe (`material_an_station`) und `fahrzeug_frei`. |
| **T6 · Montagevoraussetzungen** | In zwei getrennten Läufen fehlt bei der Werkstückankunft einmal eine Komponente und einmal der Abschluss eines technischen Vorgängers. | Beim ersten Ankunftsereignis beginnt keine Montage. Die Ursache geht aus dem Protokoll hervor. Ein späterer Montagestart setzt eine zulässige Bearbeitungsmöglichkeit und erfüllte Voraussetzungen voraus. |
| **T7 · Zeitweiser Fahrzeugentzug** | Der Entzug eines Robotinos wird während eines laufenden Transports angefordert. | Der Transport wird abgeschlossen. Der Entzug beginnt erst im freien Zustand. Während der Sperre erhält der Robotino keine neue Lieferung. |
| **T8 · Vergleich und Wiederholbarkeit** | Alle drei Regeln laufen im Basisfall und in beiden Stressfällen. In der Sensitivitätsanalyse werden die Fahrdauern gezielt variiert. Ein Lauf wird mit identischer Konfiguration wiederholt. | Innerhalb jedes Vergleichs gelten dieselben Eingaben und Ressourcen. Wiederholungen mit identischer Konfiguration erzeugen dieselben Ereignisse und Kennzahlen. |

### Abstimmung mit Viola am 08.12.2026

T3 und T5 sind vereinbarte Modellannahmen bis zum Referenzpaket. Für T5 wird der Platz frei, sobald der letzte für die Box vorgesehene Materialsatz verbraucht ist. Die Abholung der Leerbox gehört zu Team A. Ein eigenes Ereignis `box_entnommen` ist für die satzbasierte Prüfung entbehrlich. Laut Viola wechselte die Box in drei beobachteten Fällen rund 5 s nach dem letzten Montageende den Platz. Daraus folgt weder eine feste Verzögerung noch eine gesicherte Grenze von einer vollen Box. Im Modell gelten weiterhin zwei Plätze je Station.

Stand der Umsetzung: T3 ist mit FIFO geprüft. In T5 sind Fahrzeugbindung, Wartezeit und Kapazitätsgrenze mit vorgegebener Freigabe geprüft. Die automatische Freigabe ist offen. Der Simulator bucht Komponenten bisher beim Montagestart, die satzbasierte P5-Prüfung gibt den Platz erst beim letzten Montageende frei. Vor dem abschließenden T5-Nachweis den Freigabezeitpunkt in Simulation und Prüfung angleichen. Siehe [Prüfprogramm, Abschnitt 5](pruefprogramm.md).

## Versuchsplan und Übergaben

| Versuch | Bedingung |
| --- | --- |
| **Basisfall** | Gleichmäßiger Produktionsbedarf. |
| **Stressfall 1** | Mehrere Stationen benötigen gleichzeitig Material und haben unterschiedlich dringende Bearbeitungsmöglichkeiten. |
| **Stressfall 2** | Ein Robotino wird zeitweise entzogen, sobald er frei ist. |
| **Sensitivitätsanalyse** | Fahrdauern anhand einer dokumentierten Datenunsicherheit variieren. |

Der Hauptvergleich verwendet feste Dauern. Die Szenarien für die Parameterwahl werden von den abschließenden Prüfszenarien getrennt. Je Lauf werden Konfiguration, Transportregel, Ereignisprotokoll und der Zustand offener Vorgänge am Laufende festgehalten.

Moritz führt die Modelltests und Versuchsläufe durch. Viola prüft die erzeugten Protokolle unabhängig, insbesondere auf Mengen- und Kapazitätsverstöße, Vorgängerfolgen und Doppelbindungen. Orkun wertet die Vergleichsläufe aus. Für die Präsentation stehen materialbedingt verpasste Bearbeitungsmöglichkeiten, Montageverzögerungen und Leerfahrtdauer im Vordergrund.
