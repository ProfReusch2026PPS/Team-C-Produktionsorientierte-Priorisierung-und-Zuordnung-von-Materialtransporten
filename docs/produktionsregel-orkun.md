# Arbeitspaket B – Produktionsorientierte Zuordnungsregel

Stand: 08.12.2026 · Verantwortlich: Orkun Yavas

## Entscheidung der Regel

`regel_produktion` in `src/planer.py` priorisiert Produktionswirkung vor Transportaufwand.

Zielhierarchie:

1. Aging: Eine Lieferung, die mindestens `aging_grenze` wartet (Default 600 s), darf nicht dauerhaft verdrängt werden.
2. Produktionsbedarf: Lieferungen mit einem bekannten, passenden Bedarf werden vor reinen Vorratslieferungen bedient.
3. Unter produktionsrelevanten Lieferungen hat der zeitlich nächste Bedarf Vorrang.
4. Die erwartete Materialankunft wird aus aktueller Zeit + Leerfahrt + Lastfahrt berechnet; Verspätung dient innerhalb gleicher Produktionslage als weiteres Kriterium.
5. Danach entscheidet die kürzere Leerfahrt.
6. Letzter deterministischer Tie-Break: Lieferungs-ID, dann Fahrzeug-ID.

Eine Lieferung passt zu einem Produktionsbedarf, wenn ihr `ziel` der Bedarfsstation entspricht und das Werkstück in `saetze` enthalten ist.

## Erwartete Felder in `zustand`

`zustand` ist ein Dictionary. Für die Produktionsregel sind folgende Einträge definiert:

### `produktionsbedarf` – erforderlich für Produktionspriorisierung

Liste von Dictionaries:

- `werkstueck`: Werkstück-ID, z. B. `P1.1`
- `station`: Zielstation, z. B. `RASS2`
- `bedarf_ab`: Zeitpunkt der nächsten bekannten Bearbeitungsmöglichkeit in Sekunden
- `material_fehlend`: optional, Default `True`
- `vorgaenger_fertig`: optional, Default `True`
- `station_frei`: optional, Default `True`

Die drei booleschen Zustände müssen von der Simulation mit dem zum Entscheidungszeitpunkt bekannten Zustand aktualisiert werden.

### `zulaessige_paarungen` – optional

Iterable aus `(fahrzeug_id, lieferung_id)`. Ist das Feld nicht vorhanden, nimmt die Regel an, dass alle übergebenen freien Fahrzeuge die offenen Lieferungen übernehmen dürfen.

### `angekuendigte_lieferungen` – optional, für bewusstes Zurückhalten

Bekannte, noch nicht bereite Lieferungen mit denselben relevanten Lieferfeldern wie `offene`:
`id`, `bereit`, `abholort`, `ziel`, `saetze`.

### Regelparameter

- `rueckhalte_horizont`: Default 30 s
- `aging_grenze`: Default 600 s

Diese Parameter werden am Konkurrenzfall festgelegt und danach für die getrennten Basis- und Stressvergleiche nicht nachträglich auf das Ergebnis angepasst.

## Neuplanung / Trigger in SimPy

Die Regel soll neu aufgerufen werden bei:

1. `lieferbereit`: eine neue Lieferung wird verfügbar. Das ist insbesondere der notwendige Folgetrigger, wenn zuvor ein Fahrzeug bewusst zurückgehalten wurde.
2. `fahrzeug_frei`: ein bindender Transport endet und das Fahrzeug wird wieder disponierbar.
3. `werkstueck_ankunft`: der Produktionsbedarf an einer Station ändert sich.
4. `montage_ende` bzw. Änderung von `station_frei`: eine Station wird wieder verfügbar.
5. Abschluss eines technischen Vorgängers, wenn dadurch `vorgaenger_fertig` für einen bekannten Bedarf wechselt.
6. Materialzugang bzw. Komponentenverbrauch, wenn dadurch `material_fehlend` wechselt.
7. Beginn/Ende eines Fahrzeugentzugs oder Änderung einer sonstigen relevanten Fahrzeugverfügbarkeit.

Beauftragte Transporte bleiben bindend und werden durch eine Neuplanung nicht umverteilt.

## Entscheidung zum Zurückhalten

**Ja, die produktionsorientierte Regel darf ein freies Fahrzeug bewusst kurz zurückhalten**, obwohl eine reine Vorratslieferung bereitsteht.

Das ist nur zulässig, wenn:

- aktuell keine offene Lieferung einen bekannten Produktionsbedarf deckt,
- eine noch nicht bereite, aber bereits bekannte Lieferung innerhalb des `rueckhalte_horizont` produktionskritisch wird,
- keine Lieferung die `aging_grenze` erreicht hat.

Die Regel gibt in diesem Fall `[]` zurück. Die Simulation startet keinen Transport. Die nächste bekannte Lieferbereitschaft löst über `lieferbereit` zwingend eine neue Planung aus.

Im Konkurrenzfall bedeutet das: R25 kann bei t=10 die Vorratslieferung L2 stehen lassen, weil L3 bei t=25 bereit wird und Material für P1.1 an RASS2 ab t=300 liefert. Bei t=25 wird neu geplant.

## Kleiner Prüffall

`python -m src.produktion_orkun`

Prüffall 1 enthält zwei wartende Lieferungen und nur ein freies Fahrzeug:

- `L_VORRAT`: seit t=0 bereit, Bedarf erst t=1000
- `L_BEDARF`: seit t=10 bereit, Produktionsbedarf t=100
- Entscheidung bei t=20

Erwartung:

```python
[("R1", "L_BEDARF")]
```

Damit wird nachgewiesen, dass die Regel nicht FIFO kopiert, sondern die Produktionswirkung priorisiert.

Prüffall 2 bildet die Rückhalteentscheidung ab: bei t=10 wartet L2 als Vorrat, L3 wird bei t=25 produktionskritisch bereit. Erwartete Rückgabe bei t=10 ist `[]`.

## Vergleichsläufe und Eingabedateien

Für die spätere Bewertung gilt:

- Die Regelparameter werden zunächst am Konkurrenzfall festgelegt.
- Die abschließende Bewertung erfolgt anschließend auf getrennten Basis- und Stressfällen mit unveränderten Regelparametern.
- Innerhalb eines Vergleichs unterscheiden sich die Läufe nur durch die Entscheidungsregel bzw. ausdrücklich ausgewiesene Versuchsparameter.
- Die Eingabedateien für Basisfall und Stressfälle gehören zu Arbeitspaket C (Versuchsläufe) und werden von Moritz erstellt; Orkun bestätigt die für die Regel benötigten Felder und wertet die Regelvergleiche aus. Viola prüft Datenherkunft und Ergebnisse unabhängig.
