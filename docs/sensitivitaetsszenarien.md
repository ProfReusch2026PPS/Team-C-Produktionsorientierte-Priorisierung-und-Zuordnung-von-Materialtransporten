# Szenarien für die Sensitivitätsanalyse (Stand 07.12.2026)

Arbeitspaket A (Viola) für Arbeitspaket C (Moritz). Szenariotabelle: [`data/testdaten/sensitivitaet/szenarien.csv`](../data/testdaten/sensitivitaet/szenarien.csv), Laden: [`src/sensitivitaet.py`](../src/sensitivitaet.py).

**Geprüfte Quellen, in dieser Reihenfolge:** `README.md`, `docs/`, `ergebnisse/`, `data/testdaten/`, `src/simulation.py` im Repo; danach die Aufgabenstellung `Pruefungsprojekte_IoT_Factory_Studierende.pdf` (Stand 30.10.2026).

## 1. Welche Unsicherheit untersucht wird: die Fahrzeit

**Vorgaben:**
- Aufgabenstellung S. 5 (Team C): „Variieren Sie zusätzlich unsichere Fahrdauern oder Werkstückankunftszeiten.“
- Aufgabenstellung S. 7: „Untersuchen Sie eine wesentliche Datenunsicherheit oder Bereinigungsentscheidung aus Ihrer Datenanalyse.“
- `README.md` Zeile 299 und `docs/simpy-arbeitsplan.md` Zeile 62 nennen ebenfalls die Fahrdauern.

**Auswahl: Fahrzeit PICKSORT ↔ RASS.** Begründung:
1. **Wesentliche Datenunsicherheit aus unserer Datenanalyse.** Fahrzeiten stehen nicht im MES (`TransportTime` = 0, Befundregister Zeilen 6–7). Unsere Werte sind eine Szenarioannahme aus dem Lieferzeit-Proxy (Befundregister Zeile 14, `docs/parameter-und-testdaten.md` Zeile 24). Der Proxy enthält Warten und Übergabe, die reine Fahrt ist eher kürzer.
2. **Direkter Bezug zur Planungsfrage.** Die Referenzregeln entscheiden über die Leerfahrtdauer, und die Fahrzeit bestimmt, ob eine Lieferung rechtzeitig ankommt.
3. **Die Simulation kann sie heute schon variieren.** `Modell` in `src/simulation.py` nimmt eine Fahrzeitfunktion entgegen (`fahrzeit_fn`).

**Nicht ausgewählt:**
- **Werkstückankunftszeiten:** im Konkurrenzfall als Szenarioannahme gesetzt, nicht aus einer Datenanalyse abgeleitet. Werkstückankünfte sind in der Simulation noch nicht modelliert.
- **Umlaufzeit bei Materialmangel (W1):** keine Datenunsicherheit, sondern eine fehlende Vorgabe, die laut Aufgabenstellung S. 4 das Referenzpaket festlegt.
- **Montagedauern:** Für das Produkt WPNo 1000 streuen sie kaum (RASS2 Q1–Q3 121–122 s, `ergebnisse/parametertabelle.csv` Zeilen 2–4).

## 2. Werte je Szenario

Quelle aller Fahrzeiten: `ergebnisse/parametertabelle.csv`, Zeilen 7–9 (n = 84 / 77 / 68 Kommissionieraufträge). Die Werte gelten symmetrisch, also auch für die Leerfahrt.

| Stufe | Spalte | RASS1 | RASS2 | RASS3 |
|---|---|---:|---:|---:|
| niedrig | q1 | 99 s | 103 s | 103 s |
| basis | wert (Median) | 123 s | 132 s | 141 s |
| hoch | q3 | 171 s | 158 s | 203 s |

Stationsgenaue Quartile statt des Gesamtwerts (Zeile 10: 102 / 131 / 171 s), weil die Stationen unterschiedlich weit entfernt sind und RASS3 nach oben deutlich stärker streut.

## 3. Was in allen Szenarien gleich bleibt

Zeilen mit `szenario = alle` in der CSV:

| Parameter | Wert | Quelle |
|---|---|---|
| aktive Robotinos | 2 (R24, R25) | Parametertabelle Zeile 13 |
| Startposition | PICKSORT | ANNAHME, Befundregister Zeile 15 |
| Be- und Entladen | 0 s (in Fahrzeit enthalten) | Parametertabelle Zeile 11 |
| Montagedauer RASS1 / RASS2 / RASS3 | 136 / 121 / 63 s | Parametertabelle Zeilen 2–4 |
| Boxplätze je RASS | 2 | Parametertabelle Zeilen 14–16 |
| Umlaufzeit RASS2 | 150 s | ANNAHME W1, `docs/montage-rass2-boxinhalt-wiederkehr.md` (PR #5) |
| Dauern | fest, nicht zufällig | Aufgabenstellung S. 7: „Der Hauptvergleich verwendet feste Dauern.“ |

Innerhalb eines Vergleichs ändern sich nur die Regel und die Fahrzeitstufe (Aufgabenstellung S. 7; `README.md` Zeile 301).

## 4. Trennung von Parameterwahl und abschließender Prüfung

Aufgabenstellung S. 7: „Parameterwahl und abschließende Prüfung erfolgen auf getrennten Szenarien.“

> **⚠ ANNAHME (Auslegung) · Getrennt wird über die Eingangsdaten, nicht über die Fahrzeitstufen.**
> - **Parameterwahl** (`PW-…`): Konkurrenzfall `data/testdaten/konkurrenz_2rass`. Hier stimmt Orkun die eigene produktionsorientierte Regel ab.
> - **Abschließende Prüfung** (`AP-…`): Basisfall, Stressfall 1 und Stressfall 2 (Aufgabenstellung S. 5). Diese Datensätze legt Moritz noch an; sie dürfen nicht zum Abstimmen der Regel benutzt werden.
>
> Begründung: Wird eine Regel auf denselben Daten abgestimmt und bewertet, wirkt sie besser, als sie ist. Die Fahrzeitstufen sind in beiden Rollen gleich, damit die Ergebnisse vergleichbar bleiben. Die Aufgabenstellung sagt nicht ausdrücklich, *wie* getrennt wird. Von Viola am 07.12.2026 bestätigt; Bestätigung durch Moritz und Orkun im Review von PR #6.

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

**Was in `src/simulation.py` noch fehlt:**
1. Auswahl eines Sensitivitätsszenarios beim Aufruf, z. B. `--fahrzeit PW-fahrzeit-hoch`, und den Szenarionamen im Dateinamen des Ereignisprotokolls.
2. Werkstückankünfte, Montage und Weiterfahrt mit Umlaufzeit (bisher TODO in `src/simulation.py`, Zeilen 6–7); erst dann wirkt sich die Fahrzeit auf verpasste Bearbeitungen aus.
3. Die Eingangsdaten für Basisfall und Stressfälle (für die `AP-`Szenarien).

## 6. Vorschau: Wirkung im Konkurrenzfall

Handrechnung mit `regel_fifo` und `regel_gesamt` aus `src/planer.py` (Ankunft der Box an der Station). Ersetzt nicht die Simulation.

| Szenario | Ankunft L1 / L2 / L3 / L4 | L3 zu spät (Bedarf ab 300 s) | Leerfahrt gesamt |
|---|---|---:|---:|
| PW-fahrzeit-niedrig | 99 / 109 / 301 / 311 s | 1 s | 198 s |
| PW-fahrzeit-basis | 123 / 133 / 378 / 388 s | 78 s | 246 s |
| PW-fahrzeit-hoch | 171 / 181 / 500 / 510 s | 200 s | 342 s |

Beide Referenzregeln entscheiden in allen drei Stufen gleich. Auch im günstigsten Fall kommt L3 knapp zu spät; mit der Weiterfahrtregel (W1–W3) kostet schon 1 s Verspätung eine ganze Runde. Die Fahrzeitstufe verändert also das Ergebnis deutlich.

## 7. Offene Punkte

1. **Trennung Parameterwahl / abschließende Prüfung** (Abschnitt 4): von Viola bestätigt, Bestätigung durch Moritz und Orkun offen.
2. **Eingangsdaten für Basisfall und Stressfälle** fehlen noch (Moritz).
3. **Umlaufzeit, Weiterfahrtweg und Montageprioritäten** hängen am fehlenden **Referenzpaket** (Aufgabenstellung S. 4–5). Kommt es, ändert sich der konstante Wert `umlaufzeit_RASS2`, nicht die Fahrzeitszenarien.
4. **Fahrzeiten messen:** Ein paar Stoppuhrmessungen PICKSORT → RASS im Labor würden die Annahme durch eine Beobachtung ersetzen und die Spannweite eingrenzen.
