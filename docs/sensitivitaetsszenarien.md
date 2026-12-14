# Szenarien für die Sensitivitätsanalyse (Stand 07.12.2026)

Arbeitspaket A (Viola) für Arbeitspaket C (Moritz). Szenariotabelle: [`data/testdaten/sensitivitaet/szenarien.csv`](../data/testdaten/sensitivitaet/szenarien.csv), Laden: [`src/sensitivitaet.py`](../src/sensitivitaet.py).

**Geprüfte Quellen, in dieser Reihenfolge:** `README.md`, `docs/`, `ergebnisse/`, `data/testdaten/`, `src/simulation.py` im Repo; danach die Aufgabenstellung `Pruefungsprojekte_IoT_Factory_Studierende.pdf` (Stand 30.10.2026).

## 1. Welche Unsicherheit untersucht wird: die Fahrzeit

**Vorgaben:**
- Aufgabenstellung S. 5 (Team C): „Variieren Sie zusätzlich unsichere Fahrdauern oder Werkstückankunftszeiten.“
- Aufgabenstellung S. 7: „Untersuchen Sie eine wesentliche Datenunsicherheit oder Bereinigungsentscheidung aus Ihrer Datenanalyse.“
- `README.md`, Abschnitt „Vergleichsversuche und Sensitivität“, und `docs/simpy-arbeitsplan.md`, Abschnitt „Versuchsplan und Übergaben“, nennen ebenfalls die Fahrdauern.

**Auswahl: Fahrzeit PICKSORT ↔ RASS.** Begründung:
1. **Wesentliche Datenunsicherheit aus unserer Datenanalyse.** Fahrzeiten stehen nicht im MES (Befundregister: „TransportTime = 0“ in `tblstepdef` und `tblfinstep`). Unsere Werte sind eine Szenarioannahme aus dem Lieferzeit-Proxy (Befundregister: „Fahrzeit PICKSORT <-> RASS nicht im MES“; `docs/parameter-und-testdaten.md`, Abschnitt „Entscheidungen“).
2. **Direkter Bezug zur Planungsfrage.** Die Referenzregeln entscheiden über die Leerfahrtdauer, und die Fahrzeit bestimmt, ob eine Lieferung rechtzeitig ankommt.
3. **Die Simulation kann sie heute schon variieren.** `Modell` in `src/simulation.py` nimmt eine Fahrzeitfunktion entgegen (`fahrzeit_fn`).

**Nicht ausgewählt:**
- **Werkstückankunftszeiten:** im Konkurrenzfall als Szenarioannahme gesetzt, nicht aus einer Datenanalyse abgeleitet. Werkstückankünfte sind in der Simulation noch nicht modelliert.
- **Umlaufzeit bei Materialmangel (W1):** keine Datenunsicherheit, sondern eine Regel, die laut Aufgabenstellung S. 4 das Referenzpaket festlegt. Das Referenzpaket sind die MES-Snapshots (Aussage von Prof. Reusch vom 12.12.2026, mündlich gegenüber einem Mitstudenten, an das Team weitergegeben); sie enthalten keine Wiederkehrregel. Das Team hat 150 s als Modellgrundlage festgelegt ([`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A08; ⚠ ANNAHME W1, Spanne 150–195 s nach `docs/montage-rass2-boxinhalt-wiederkehr.md`). Sie wird nicht als Sensitivitätsgröße variiert; ein Vergleich mit 195 s ist laut A08 optional und getrennt auszuweisen.
- **Montagedauern:** für das Produkt WPNo 1000 eng um den Median (RASS2 Q1–Q3 121–122 s, RASS3 62–64 s). An RASS1 gibt es aber Ausreißer: 15 von 87 Durchläufen dauern länger als 300 s, vermutlich Störungen (`ergebnisse/parametertabelle.csv`, Parameter `montagedauer_RASS1`, Spalte „bereinigung“). Für die Planungsfrage ist die Fahrzeit trotzdem die wichtigere Größe, weil sie jede Zuordnung betrifft und nicht nur einzelne Störfälle.

## 2. Werte je Szenario

> **⚠ ANNAHME · Gemeinsamer Faktor auf die Mediane je Station.**
> - **basis:** Median je Station (`ergebnisse/parametertabelle.csv`, Parameter `fahrzeit_PICKSORT_RASS1` bis `_RASS3`; n = 84 / 77 / 68).
> - **niedrig / hoch:** Median × Faktor. Die Faktoren stammen aus der Verteilung über alle 229 Kommissionieraufträge (Parameter `fahrzeit_sensitivitaet`: Q1 102 s, Median 131 s, Q3 171 s): niedrig = 102/131 = **0,7786**, hoch = 171/131 = **1,3053**.
>
> Begründung: So wird genau eine Größe variiert, alle Stufen beruhen auf derselben, größeren Stichprobe, und die Reihenfolge der Stationen bleibt erhalten. Die früheren Quartile je Station kehrten die Reihenfolge in „hoch“ um (RASS1 171 s über RASS2 158 s).
> Einschränkung: Der Proxy enthält Warten auf ein Fahrzeug und Übergabe. Q1 ist deshalb **keine Untergrenze der reinen Fahrt**; „niedrig“ ist eine günstige Variante, kein Mindestwert.

| Stufe | RASS1 | RASS2 | RASS3 |
|---|---:|---:|---:|
| niedrig (× 0,7786) | 96 s | 103 s | 110 s |
| basis (Median) | 123 s | 132 s | 141 s |
| hoch (× 1,3053) | 161 s | 172 s | 184 s |

Die Werte gelten symmetrisch, also auch für die Leerfahrt.

## 3. Was in allen Szenarien gleich bleibt

Zeilen mit `szenario = alle` in der CSV:

| Parameter | Wert | Quelle |
|---|---|---|
| aktive Robotinos | 2 (R24, R25) | Parametertabelle, `robotinos_aktiv`: aus Statusmeldungen abgeleitet, vom Team als plausibel bewertet, nicht im Labor bestätigt |
| Startposition | PICKSORT | ANNAHME, Befundregister „Startposition der Robotinos nicht protokolliert“ |
| Be- und Entladen | 0 s (in Fahrzeit enthalten) | Parametertabelle, `beladen_entladen` |
| Montagedauer RASS1 / RASS2 / RASS3 | 136 / 121 / 63 s | Parametertabelle, `montagedauer_RASS1` bis `_RASS3` |
| Boxplätze je RASS | 2 | Parametertabelle, `boxplaetze_RASS1` bis `_RASS3` (MES-Stammdaten, im Labor nicht bestätigt) |
| Umlaufzeit RASS2 | 150 s (Spanne 150–195 s) | ANNAHME W1, `docs/montage-rass2-boxinhalt-wiederkehr.md` (PR #5) |
| Dauern | fest, nicht zufällig | Aufgabenstellung S. 7: „Der Hauptvergleich verwendet feste Dauern.“ |

Innerhalb eines Vergleichs ändern sich nur die Regel und die Fahrzeitstufe (Aufgabenstellung S. 7; `README.md`, Abschnitt „Vergleichsversuche und Sensitivität“).

## 4. Trennung von Parameterwahl und abschließender Prüfung

Aufgabenstellung S. 7: „Parameterwahl und abschließende Prüfung erfolgen auf getrennten Szenarien.“

> **⚠ ANNAHME (Auslegung) · Getrennt wird über die Eingangsdaten, nicht über die Fahrzeitstufen.**
> - **Parameterwahl** (`PW-…`): Konkurrenzfall `data/testdaten/konkurrenz_2rass`. Hier stimmt Orkun die eigene produktionsorientierte Regel ab.
> - **Abschließende Prüfung** (`AP-…`): Basisfall, Stressfall 1 und Stressfall 2 (Aufgabenstellung S. 5). Diese Datensätze dürfen nicht zum Abstimmen der Regel benutzt werden.
>
> Begründung: Wird eine Regel auf denselben Daten abgestimmt und bewertet, wirkt sie besser, als sie ist. Die Fahrzeitstufen sind in beiden Rollen gleich, damit die Ergebnisse vergleichbar bleiben. Die Aufgabenstellung sagt nicht ausdrücklich, *wie* getrennt wird. Von Viola am 07.12.2026 bestätigt; Bestätigung durch Moritz und Orkun im Review von PR #6.

> **⚠ ANNAHME · Wer die Eingangsdaten für Basisfall und Stressfälle anlegt, ist nicht festgelegt.**
> In `README.md` (Team-Tabelle, Arbeitspaket C) steht, dass Moritz Basisfall, zwei Stressfälle und Sensitivitätsanalyse **durchführt**; im Abschnitt „Zusammenarbeit und nächste Schritte“ steht nur, dass Viola **einen gemeinsamen Testdatensatz** bereitstellt. Auch `docs/simpy-arbeitsplan.md` sagt nicht, wer die Eingangsdaten **anlegt**. Hier wird angenommen, dass sie im Arbeitspaket C entstehen, weil sie eng an die Versuchsdurchführung gebunden sind.
> **Frage an Moritz:** Legst du die Eingangsdaten für Basisfall und Stressfälle an, oder soll das Arbeitspaket A sie aus den MES-Daten ableiten?

**Vorschlag: Wie sich die Datensätze der abschließenden Prüfung unterscheiden müssen.** Der Konkurrenzfall (Parameterwahl) ähnelt einem Stressfall 1. Damit die abschließende Prüfung nicht auf „fast denselben“ Daten läuft:
1. **Vorab erzeugen und einfrieren,** bevor die eigene Regel abgestimmt wird (Aufgabenstellung S. 7: „vorab erzeugte Eingangs- und Dauerverläufe“). Änderungen danach nur mit Begründung und Commit-Hinweis.
2. **Andere Zeitpunkte,** nicht durch kleines Verschieben des Konkurrenzfalls gewonnen: andere Bereitstellungsfolge, andere Werkstückankünfte, andere Zahl von Aufträgen.
3. **Andere Stationspaarungen** für Stressfall 1, z. B. RASS2 und RASS3 statt RASS1 und RASS2, damit eine auf RASS1/RASS2 abgestimmte Regel nicht im Vorteil ist.
4. **Gleiche Struktur und Ressourcen** wie im Hauptvergleich (2 Robotinos, Boxplätze, feste Dauern), damit nur die Eingangsdaten verschieden sind.
5. **Stressfall 2** (Fahrzeugentzug) gibt es in der Parameterwahl gar nicht; er ist damit von sich aus getrennt.

## 5. Aufruf

```
python -m src.sensitivitaet          # Übersicht aller Szenarien
```

```python
from src.sensitivitaet import fahrzeit_fn, szenarien
from src.testdatensatz import KONKURRENZ, lade_testdatensatz

for s in szenarien("Parameterwahl"):                     # PW-fahrzeit-niedrig / -basis / -hoch
    fahrzeuge, _, lieferungen, bedarf = lade_testdatensatz(KONKURRENZ)
    m = Modell(env, regel, fahrzeuge, lieferungen,
               fahrzeit_fn=fahrzeit_fn(s), beladezeit=0, entladezeit=0)
```

**Was die Simulation dafür braucht (die Datei `src/simulation.py` ändere ich nicht):**
1. Pflicht ist nur die Sensitivitätsanalyse selbst (Aufgabenstellung S. 7). Die Fahrzeitstufen lassen sich heute schon über `Modell(fahrzeit_fn=fahrzeit_fn("PW-fahrzeit-hoch"))` einsetzen. *Optional:* eine Auswahl beim Aufruf, z. B. `--fahrzeit PW-fahrzeit-hoch`, mit dem Szenarionamen im Dateinamen des Ereignisprotokolls.
2. Weiterfahrt und Wiederkehr bei Materialmangel (Montage ist im Branch `moritz/simpy-modell-versuchslaeufe` begonnen, T1); erst dann wirkt sich die Fahrzeit auf verpasste Bearbeitungen aus. In „hoch“ kommt auch L1 an RASS1 zu spät, dort wird ebenfalls eine Wiederkehr gebraucht (Umlaufzeit für RASS1 bis RASS3: `ergebnisse/parametertabelle.csv`, `umlaufzeit_RASS1_bis_RASS3`).
3. Die Eingangsdaten für Basisfall und Stressfälle (für die `AP-`Szenarien, siehe Abschnitt 4).

## 6. Vorschau: Wirkung im Konkurrenzfall

Handrechnung mit `regel_fifo` und `regel_gesamt` aus `src/planer.py` (Ankunft der Box an der Station). Ersetzt nicht die Simulation. Bedarf laut `werkstueckbedarf.csv`: RASS1 ab 130 s (P1.1), RASS2 ab 300 s (P1.1).

| Szenario | Ankunft L1 / L2 / L3 / L4 | L1 zu spät (Bedarf ab 130 s) | L3 zu spät (Bedarf ab 300 s) | Leerfahrt gesamt |
|---|---|---:|---:|---:|
| PW-fahrzeit-niedrig | 96 / 106 / 295 / 305 s | 0 s | 0 s (5 s Puffer) | 192 s |
| PW-fahrzeit-basis | 123 / 133 / 378 / 388 s | 0 s | 78 s | 246 s |
| PW-fahrzeit-hoch | 161 / 171 / 494 / 504 s | **31 s** | 194 s | 322 s |

Beide Referenzregeln entscheiden in allen drei Stufen gleich. In „hoch“ kommt **auch L1 zu spät** (161 s > 130 s), dann fehlt das Material an beiden Stationen. In „niedrig“ ist die RASS2-Box knapp rechtzeitig. Ob eine Lieferung rechtzeitig ist, kippt also innerhalb der untersuchten Spanne; mit der Weiterfahrtregel kostet jede Verspätung eine ganze Runde.

## 7. Offene Punkte

1. **Trennung Parameterwahl / abschließende Prüfung** (Abschnitt 4): **Erledigt (09.12.2026).** Von Viola, Orkun ([`produktionsregel-orkun.md`](produktionsregel-orkun.md), „Vergleichsläufe und Eingabedateien“) und Moritz ([`simpy-arbeitsplan.md`](simpy-arbeitsplan.md), „Versuchsplan und Übergaben“) bestätigt.
2. **Wer die Eingangsdaten für Basisfall und Stressfälle anlegt** (Abschnitt 4): **Erledigt (07.12.2026).** Moritz (README, „Offene Fragen zu Schnittstellen und Anlagenregeln“; [`produktionsregel-orkun.md`](produktionsregel-orkun.md), „Vergleichsläufe und Eingabedateien“).
3. **Umlaufzeit, Weiterfahrtweg und Montageprioritäten:** ~~hängen am fehlenden Referenzpaket~~ Geklärt 12.12.2026: Das Referenzpaket sind die MES-Snapshots; die Regeln hat das Team als Modellgrundlage festgelegt ([`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A08, A09). **Offen:** Weg an Station 10 (150 oder 195 s). Ändert sich die Umlaufzeit, ändert sich der konstante Wert `umlaufzeit_RASS1_bis_RASS3`, nicht die Fahrzeitszenarien.
4. **Fahrzeiten messen:** Ein paar Stoppuhrmessungen PICKSORT → RASS im Labor würden die Annahme durch eine Beobachtung ersetzen und die Spanne eingrenzen.

**Merge-Reihenfolge:** zuerst `viola/datenqualitaet-ueberarbeitung` (Spalte `saetze`, umbenannte Auftragsspalten), dann #5, dann dieser PR #6, dann #7.
