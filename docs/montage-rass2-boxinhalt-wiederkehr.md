# Montage an RASS2: Boxinhalt, Verbrauch und Wiederkehr (Stand 07.12.2026)

Antwort auf die offenen Punkte aus `README.md` (Zeile 170, „Boxinhalt und Verbrauch je Werkstück“) und `docs/simpy-arbeitsplan.md` (M3: „Komponenten, Mengen und Verbrauch je Werkstück sowie die Wiederkehrregel bei Materialmangel klären“).

**Geprüfte Quellen, in dieser Reihenfolge:**
1. Repo: `README.md`, `docs/`, `data/testdaten/`, `ergebnisse/`
2. Aufgabenstellung `Pruefungsprojekte_IoT_Factory_Studierende.pdf` (Stand 30.10.2026)
3. Einführungsunterlagen „Studenten Reusch-2“: `MES_rendered.pdf` (MES-Doku von R. Sliwinski), `EN_MES4_Manual.pdf` (Festo), `DE_Beschreibung-Datenbank_v01.pdf`, `Datenbank Inhalte.xlsx`, `old_ER-Modell MES4 Datenbank.pdf`, `Anleitung Verwendung MES-Datenbank-Dump.pdf`
4. MES-Snapshots vom 09.11.2026 (lokal, nicht im Repo, da sie Passwörter enthalten)
5. Repo `ProfReusch2026PPS/Lehrunterlagen`, Branch `main` (Kapitel 00–14): allgemeine PPS-Lehrunterlagen, **keine Angaben zur IoT Factory** (gesucht nach Referenzpaket, Wiederkehr, Weiterfahrt, RASS, Robotino, Umlauf, Materialmangel, Carrier, Montagepriorität)

Belegstellen aus den Snapshots stehen als Tabellenauszüge A1–A10 am Ende.
**Nicht vorhanden:** das **Referenzpaket**. Laut Aufgabenstellung legt es genau die Wiederkehrregel fest (siehe Abschnitt 1).

**Testfall:** Werkstück P1.1 braucht ab 300 s Material an RASS2, Box L3 kommt bei 378 s an (`data/testdaten/konkurrenz_2rass`).

---

## 1. Rückkehr bei Materialmangel

**Was passiert:** Das Werkstück **fährt weiter**, es wartet nicht an der Station.
- Aufgabenstellung S. 4 (Team C): „Fehlt Material, fährt das Werkstück weiter; eine vorgesehene Bearbeitungsmöglichkeit kann ungenutzt bleiben.“
- Aufgabenstellung S. 5: „Fehlendes Material darf nicht automatisch ein vor der Station wartendes Werkstück erzeugen.“
- `README.md` Zeile 181: „Fehlt Material, fährt das Werkstück gemäß Anlagenlogik weiter. Eine Bearbeitungsmöglichkeit kann dadurch entfallen und erst bei einer späteren Wiederkehr erneut entstehen.“
- `README.md` Zeile 265: „Es entsteht dadurch **nicht automatisch ein vor der Station wartendes Werkstück**.“

**Wiederkehrzeitpunkt: nicht gefunden – soll laut Aufgabenstellung aus dem Referenzpaket kommen.**
- Aufgabenstellung S. 4: „Das Referenzpaket legt fest, wie nicht bearbeitete Werkstücke weiterfahren und wann eine erneute Bearbeitung möglich wird.“
- Aufgabenstellung S. 5: Der Werkstückzustand wird „nach der vorgegebenen Weiterfahr- und Wiederkehrregel fortgeschrieben“.

Ohne Referenzpaket geprüft und nichts gefunden:
- `README.md` Zeile 61 und 73: Wiederkehrregel als offene Laborfrage, nicht abgehakt.
- `docs/simpy-arbeitsplan.md` Zeile 47 (T2): Wiederkehr bei 40 s ausdrücklich „als Testvorgabe“.
- MES `tblcarrier`: `LastResource` und `LastPosition` sind in allen Snapshots 0, Trägerpositionen werden nicht protokolliert (A8).
- MES `tblorderpos`: Die Werkstücke stehen bei Schritt 90 an RASS2 auf „started and pending“ (A9). Das zeigt nicht, ob sie warten oder kreisen.
- MES `tblstepdef`/`tblfinstep`: `TransportTime` überall 0 (`ergebnisse/befundregister_snapshots_2026-11-09.csv`, Zeilen 6–7).
- `MES_rendered.pdf` S. 3 (Workplans): Zeiten (Transport, Ausführung) könnten hinterlegt werden, „diese sind derzeit nicht gepflegt“. Abschnitt Controlling: Transportzeiten in den Stammdaten „nicht korrekt erfasst“.
- `Datenbank Inhalte.xlsx`, Blatt „Behälter“: `tblcarrier.LastResource` = „Letzte genutzte Ressource“. Das Feld ist vorgesehen, aber nicht gefüllt (A8).
- `EN_MES4_Manual.pdf`, Abschnitte Utilities/Carrier und Production Control: keine Regel für Werkstücke ohne Material.

**Regel, nach der sich der Zeitpunkt bestimmen lässt (bis das Referenzpaket vorliegt):** Laut `tbltopology` ist das Band eine geschlossene Schleife (A7). Dass `tbltopology` den Weg des Werkstückträgers beschreibt, bestätigt `EN_MES4_Manual.pdf` S. 52: Über die Topologie wird die Richtung des Carriers in der Ressource und die „following station“ festgelegt. Von RASS2 zurück zu RASS2 sind es 10 Abschnitte. Wiederkehr = Ankunftszeit + Umlaufzeit (Summe der Fahrzeiten dieser 10 Abschnitte).

## 2. Boxinhalt und Verbrauch

L3 ist eine Szenario-Box. Reales Gegenstück: Zielbox 18 des Kommissionierauftrags 9179 für RASS2 am 09.11.2026.

| Komponente | Menge in L3 | Verbrauch P1.1 | Quelle |
|---|---|---|---|
| IoT analog PCB (PNo 813) | 3 | 1 | A1, A2 (`tblboxpos` Box 18), A4 (`tblparts`), A5 (`tblfinstepparameter` Schritt 100, Parameter 4 = 813) |
| IoT gyroscope (PNo 811) | 3 | 1 | A1, A2, A4, A5 (Schritt 110, Parameter 4 = 811) |
| Summe | 6 von 8 Boxplätzen | 2 | `tblboxdef` Box-Typ 29: 8 Positionen; `lieferungen.csv` L3: `positionen` = 6 |

**Verbrauch:** Jeder Montageschritt leert genau die Boxposition aus Parameter 2 (`SqlWrite` in `tblstepdef`, A6). Je Werkstück: Schritt 100 eine Position mit 813, Schritt 110 eine Position mit 811 (A5).

**Annahme „L3 enthält drei vollständige Sätze, je einen für P1.1, P1.2, P1.3“: passt.** In A2 sind die Positionen der Box 18 an RASS2 einzelnen Werkstücken zugeordnet: 9176.1 (813 bereits verbaut, 811 offen), 9178.1 (813 + 811), 9178.2 (813 + 811). Im MES ist jeder Satz **fest einem Werkstück zugeordnet**, nicht als gemeinsamer Vorrat. Gestützt durch:
- `MES_rendered.pdf` S. 3 (Utilities): Über die Verknüpfung zu `ONo` und `OPos` in `tblboxpos` „wird gekennzeichnet ob Material bereits für die Montage in einem Auftrag reserviert wurde“.
- Aufgabenstellung S. 2 (Definition im Teil von Team A): „Ein Materialsatz umfasst die gemeinsam bereitzustellenden Komponenten eines Montagevorgangs.“ und „Jeder Satz bleibt seiner Anforderung zugeordnet.“
- Aufgabenstellung S. 4 (Team C): „Boxinhalt, Liefermenge und Bereitstellungszeitpunkt sind vorgegeben und erfüllen die bestätigten Satz- und Boxregeln.“

Ableitung: Die Menge 1 Stück je Boxposition ergibt sich daraus, dass `tblboxpos` keine Mengenspalte hat und der Montageschritt eine ganze Position leert.

## 3. Testannahmen

Die folgenden Werte stehen nicht in den vorliegenden Unterlagen. Sie sind **Annahmen für Tests**, nicht vom Labor bestätigt, und **Platzhalter bis zum Referenzpaket**: Sobald es vorliegt, gelten seine Regeln.

> **⚠ ANNAHME W1 · Umlaufzeit RASS2 → RASS2 = 150 s** (Sensitivität: 130 s)
> Begründung: 10 Bandabschnitte laut `tbltopology` (A7) × 15 s. Die 15 s sind der Median der Übergangszeit zwischen benachbarten Stationen aus `tblfinstep` (A10).
> Einschränkung: Gemessen sind nur 3 der 10 Abschnitte (RASS1 → Messen, RASS2 → Kamera, RASS3 → Funktionstest); für die übrigen 7 wird derselbe Wert übertragen. Die Messwerte enthalten das Anhalten an der nächsten Station; ein Werkstück, das nur vorbeifährt, ist eventuell schneller.

> **⚠ ANNAHME W2 · An Station 10 fährt das Werkstück über Station 11 weiter**
> Begründung: Station 10 hat drei Abgänge (11, 8, 1; A7). Über 11 ist der kürzeste Weg zurück zu RASS1 und RASS2; zu 1 (Lager) würde es die Schleife verlassen.

> **⚠ ANNAHME W3 · Kein Vorstau vor RASS2; trifft ein Werkstück auf eine belegte Station, fährt es eine weitere Runde**
> Begründung: Konsequent zu Aufgabenstellung S. 5 und README Zeile 265 („nicht automatisch ein vor der Station wartendes Werkstück“). Eine belegte Station ist laut Aufgabenstellung S. 5 eine eigene Verzögerungsursache.
> Hinweis: Laut Aufgabenstellung S. 5 bleiben „Montageprioritäten … vorgegeben“. Ob ein zurückkehrendes Werkstück Vorrang hat, wäre also ebenfalls vorzugeben, nicht vom Team zu wählen.

## 4. Testfall P1.1 unter W1–W3

Mit den Zeiten aus `data/testdaten/konkurrenz_2rass/werkstueckbedarf.csv` (Montage RASS2 121 s; P1.2 ab 436 s, P1.3 ab 572 s):

| t [s] | Ereignis |
|---|---|
| 300 | P1.1 an RASS2, kein Material → verpasste Bearbeitung, Weiterfahrt |
| 378 | L3 an RASS2 (3 Sätze) |
| 436 | P1.2 an RASS2, Material da → Montage 436–557 |
| 450 | P1.1 kehrt zurück, RASS2 belegt → weitere Runde |
| 572 | P1.3 an RASS2 → Montage 572–693 |
| 600 | P1.1 kehrt zurück, RASS2 belegt → weitere Runde |
| 750 | P1.1 kehrt zurück, RASS2 frei → **Montage 750–871** |

P1.1 verliert damit 450 s, obwohl L3 nur 78 s zu spät war. Das Ergebnis hängt stark von W3 ab und davon, ob ein zurückkehrendes Werkstück Vorrang vor neu ankommenden hat.

## 5. Offene Punkte

1. **Referenzpaket:** Liegt es vor oder wann kommt es? Laut Aufgabenstellung S. 1, 3, 4 und 5 legt es Produktionsabschnitt, Routen, Weiterfahr- und Wiederkehrregel fest. Wenn nicht verteilt: bei Prof. Reusch oder Herrn Sliwinski anfragen.
2. **Umlaufzeit** (W1): durch Referenzpaket ersetzen oder im Labor messen.
3. **Weg an Station 10** (W2): durch Referenzpaket ersetzen oder im Labor bestätigen.
4. **Vorstau und Reihenfolge an der Station** (W3): Gibt es einen Pufferplatz vor RASS2? Hat ein zurückkehrendes Werkstück Vorrang? Laut Aufgabenstellung vorgegeben, nicht Teamentscheidung. Das Ergebnis in Abschnitt 4 hängt stark davon ab.
5. **Feste Zuordnung der Materialsätze zu Werkstücken** im Modell übernehmen: durch MES-Daten, MES-Doku und Aufgabenstellung gestützt (Abschnitt 2).

## 6. Kurzfassung für die README (Textbaustein)

```markdown
**Montage an RASS2 (Stand 07.12.2026, Details: docs/montage-rass2-boxinhalt-wiederkehr.md)**
- Boxinhalt RASS2: 3× IoT analog PCB (813) + 3× IoT gyroscope (811), ein Satz je Werkstück,
  im MES fest dem Werkstück zugeordnet. Verbrauch je Werkstück: 1× 813, 1× 811. Belegt durch MES-Daten.
- Bei Materialmangel fährt das Werkstück weiter (Aufgabenstellung S. 4/5). Die Wiederkehrregel soll
  laut Aufgabenstellung das Referenzpaket vorgeben; es liegt noch nicht vor.
- TESTANNAHMEN bis zum Referenzpaket: W1 Umlaufzeit 150 s (Sensitivität 130 s), W2 Weg über Station 11,
  W3 kein Vorstau, bei belegter Station eine weitere Runde.
- Testfall P1.1: verpasste Bearbeitung bei 300 s, Montage erst bei 750 s (RASS2 bei 450 s und 600 s belegt).
```

---

## Belegstellen (Auszüge aus den MES-Snapshots vom 09.11.2026)

#### A1 · `tblboxpos`, Box 18, Snapshot 15:25 (Kommissionierung RASS2 läuft)

| BoxId | BoxPos | ONo | OPos | PNo |
|---:|---:|---:|---:|---:|
| 18 | 1 | 9179 | 1 | 813 |
| 18 | 2 | 9179 | 2 | 811 |
| 18 | 3 | 9179 | 3 | 0 |
| 18 | 4 | 9179 | 4 | 0 |
| 18 | 5 | 9179 | 5 | 0 |
| 18 | 6 | 9179 | 6 | 0 |
| 18 | 7 | 0 | 0 | 0 |
| 18 | 8 | 0 | 0 | 0 |

#### A2 · `tblboxpos`, Box 18, Snapshot 15:36 (Box an RASS2, 9176.1 in Montage)

| BoxId | BoxPos | ONo | OPos | PNo |
|---:|---:|---:|---:|---:|
| 18 | 1 | 0 | 0 | 0 |
| 18 | 2 | 9176 | 1 | 811 |
| 18 | 3 | 9178 | 1 | 813 |
| 18 | 4 | 9178 | 1 | 811 |
| 18 | 5 | 9178 | 2 | 813 |
| 18 | 6 | 9178 | 2 | 811 |
| 18 | 7 | 0 | 0 | 0 |
| 18 | 8 | 0 | 0 | 0 |

#### A3 · `tblbufferpos`, RASS2 (ResourceId 4), Snapshot 15:36

| ResourceId | BufNo | BufPos | BoxID | TimeStamp |
|---:|---:|---:|---:|:---|
| 4 | 1 | 1 | 0 | 2026-11-09 15:34:53 |
| 4 | 1 | 2 | 18 | 2026-11-09 15:34:54 |

#### A4 · `tblparts`

| PNo | Description |
|---:|:---|
| 811 | IoT gyroscope |
| 813 | IoT analog PCB |

#### A5 · `tblfinstepparameter`, WPNo 1000, Schritte 100/110 (Parameter 2 = Boxposition, Parameter 4 = PNo)

| ONo | OPos | StepNo | ParameterNo | Parameter |
|---:|---:|---:|---:|---:|
| 9176 | 1 | 100 | 2 | 1 |
| 9176 | 1 | 100 | 4 | 813 |
| 9176 | 1 | 110 | 2 | 2 |
| 9176 | 1 | 110 | 4 | 811 |
| 9178 | 1 | 100 | 2 | 3 |
| 9178 | 1 | 100 | 4 | 813 |
| 9178 | 1 | 110 | 2 | 4 |
| 9178 | 1 | 110 | 4 | 811 |
| 9178 | 2 | 100 | 2 | 5 |
| 9178 | 2 | 100 | 4 | 813 |
| 9178 | 2 | 110 | 2 | 6 |
| 9178 | 2 | 110 | 4 | 811 |

#### A6 · `tblstepdef`, WPNo 1000, Schritt 100 „assemble part from box on RASS2 - ANALOG“, Feld `SqlWrite` (Schritt 110 identisch)

```sql
UPDATE tblBufferPos INNER JOIN tblBoxPos ON (tblBufferPos.BoxID = tblBoxPos.BoxId) AND (tblBufferPos.PNo = tblBoxPos.BoxPNo)
SET tblBoxPos.ONo = 0, tblBoxPos.OPos = 0, tblBoxPos.PNo = 0
WHERE (((tblBufferPos.ResourceId)=#ResourceID) AND ((tblBufferPos.BufNo)=1) AND ((tblBoxPos.BoxPos)=( #Parameter2)));
```

#### A7 · `tbltopology`, Bandabschnitte der Schleife RASS2 → RASS2

| SourceId | TargetId | von | nach |
|---:|---:|:---|:---|
| 4 | 5 | CP-F-RASS-2 | CP-AM-CAM |
| 5 | 6 | CP-AM-CAM | CP-F-RASS-3 |
| 6 | 7 | CP-F-RASS-3 | CP-AM-FTEST |
| 7 | 10 | CP-AM-FTEST | CP-AM-MAN |
| 10 | 11 | CP-AM-MAN | CP-AM-OUT |
| 11 | 12 | CP-AM-OUT | CP-AM-MAN |
| 12 | 13 | CP-AM-MAN | CP-AM-MAN |
| 13 | 2 | CP-AM-MAN | CP-F-RASS-1 |
| 2 | 3 | CP-F-RASS-1 | CP-AM-MEASURE |
| 3 | 4 | CP-AM-MEASURE | CP-F-RASS-2 |

Weitere Abgänge an Station 10: 10 → 8 (CP-AM-iPICK), 10 → 1 (CP-F-ASRS32-P).

#### A8 · `tblcarrier`, Snapshot 15:25

| CarrierID | ONo | OPos | LastResource | LastPosition |
|---:|---:|---:|---:|---:|
| 2 | 9176 | 1 | 0 | 0 |
| 11 | 9178 | 1 | 0 | 0 |
| 14 | 9178 | 2 | 0 | 0 |

#### A9 · `tblorderpos`, Snapshot 15:25 (State 1 = „started and pending“ laut `tblstates`)

| ONo | OPos | StepNo | State | ResourceID |
|---:|---:|---:|---:|---:|
| 9176 | 1 | 90 | 1 | 4 |
| 9178 | 1 | 90 | 1 | 4 |
| 9178 | 2 | 90 | 1 | 4 |

#### A10 · Übergangszeit zwischen benachbarten Stationen (abgeleitet aus `tblfinstep`, WPNo 1000, 06/2025–11/2026)

Ende des letzten Schritts an Station A bis Start des ersten Schritts an Station B, gleiches Werkstück.

| Abschnitt | n | Median | Q1 | Q3 |
|---|---:|---:|---:|---:|
| RASS1 → Messen (2 → 3) | 87 | 15 s | 13 s | 15 s |
| RASS2 → Kamera (4 → 5) | 87 | 15 s | 14 s | 15 s |
| RASS3 → Funktionstest (6 → 7) | 85 | 14 s | 13 s | 15 s |

Die Abschnitte Messen → RASS2 und Kamera → RASS3 eignen sich nicht: Ihre Mediane (387 s bzw. 210 s) enthalten Wartezeit auf Material.
