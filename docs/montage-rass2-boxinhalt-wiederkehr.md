# Montage an RASS2: Boxinhalt, Verbrauch und Wiederkehr (Stand 07.12.2026)

Antwort auf die offenen Punkte aus `README.md` (Abschnitt „Zusammenarbeit und nächste Schritte“, offene Frage „Boxinhalt und Verbrauch je Werkstück“) und `docs/simpy-arbeitsplan.md` (Abschnitt „Meilensteine“, M3: „Komponenten, Mengen und Verbrauch je Werkstück sowie die Wiederkehrregel bei Materialmangel klären“).

**Geprüfte Quellen, in dieser Reihenfolge:**
1. Repo: `README.md`, `docs/`, `data/testdaten/`, `ergebnisse/`
2. Aufgabenstellung `Pruefungsprojekte_IoT_Factory_Studierende.pdf` (Stand 30.10.2026)
3. Einführungsunterlagen „Studenten Reusch-2“: `MES_rendered.pdf` (MES-Doku von R. Sliwinski), `EN_MES4_Manual.pdf` (Festo), `DE_Beschreibung-Datenbank_v01.pdf`, `Datenbank Inhalte.xlsx`, `old_ER-Modell MES4 Datenbank.pdf`, `Anleitung Verwendung MES-Datenbank-Dump.pdf`
4. MES-Snapshots vom 09.11.2026 (lokal, nicht im Repo, da sie Passwörter enthalten)
5. Repo `ProfReusch2026PPS/Lehrunterlagen`, Branch `main` (Kapitel 00–14): allgemeine PPS-Lehrunterlagen, **keine Angaben zur IoT Factory** (gesucht nach Referenzpaket, Wiederkehr, Weiterfahrt, RASS, Robotino, Umlauf, Materialmangel, Carrier, Montagepriorität)

Belegstellen aus den Snapshots stehen als Tabellenauszüge A1–A10 am Ende.
**Nicht vorhanden (Stand 07.12.2026, überholt, siehe Nachtrag):** das **Referenzpaket**. Laut Aufgabenstellung legt es genau die Wiederkehrregel fest (siehe Abschnitt 1).

> **Nachtrag 14.12.2026:** Das Referenzpaket sind die MES-Datenbank-Snapshots vom 09.11.2026 (Quelle 4 oben); ein weiteres Paket kommt nicht. Die Regeln des Teams sollen zu den Beobachtungen im Labor passen (Aussage von Prof. Reusch vom 12.12.2026, mündlich gegenüber einem Mitstudenten, an das Team weitergegeben). Eine Wiederkehrregel enthalten die Snapshots nicht (Abschnitt 1). Die Testannahmen W1–W3 sind deshalb als Modellgrundlage des Teams festgelegt: [`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A08 (W1–W3) und A09 (Montagepriorität). Sie bleiben Annahmen. Offen bleibt der Weg an Station 10 (W2).

**Testfall:** Werkstück P1.1 braucht ab 300 s Material an RASS2, Box L3 kommt bei 378 s an (`data/testdaten/konkurrenz_2rass`).

---

## 1. Rückkehr bei Materialmangel

**Was passiert:** Das Werkstück **fährt weiter**, es wartet nicht an der Station.
- Aufgabenstellung S. 4 (Team C): „Fehlt Material, fährt das Werkstück weiter; eine vorgesehene Bearbeitungsmöglichkeit kann ungenutzt bleiben.“
- Aufgabenstellung S. 5: „Fehlendes Material darf nicht automatisch ein vor der Station wartendes Werkstück erzeugen.“
- `README.md`, Abschnitt „Projektziel und Abgrenzung“: „Fehlt Material, fährt das Werkstück gemäß Anlagenlogik weiter. Eine Bearbeitungsmöglichkeit kann dadurch entfallen und erst bei einer späteren Wiederkehr erneut entstehen.“
- `README.md`, Abschnitt „Produktions- und Transportablauf“: „Es entsteht dadurch **nicht automatisch ein vor der Station wartendes Werkstück**.“

**Wiederkehrzeitpunkt: nicht gefunden – soll laut Aufgabenstellung aus dem Referenzpaket kommen.**
- Aufgabenstellung S. 4: „Das Referenzpaket legt fest, wie nicht bearbeitete Werkstücke weiterfahren und wann eine erneute Bearbeitung möglich wird.“
- Aufgabenstellung S. 5: Der Werkstückzustand wird „nach der vorgegebenen Weiterfahr- und Wiederkehrregel fortgeschrieben“.

Ohne Referenzpaket geprüft und nichts gefunden:
- `README.md`, Abschnitt „2. Im Labor: Anlage und Regeln verstehen“ (Tabelle, Zeile „Materialmangel“, und Checkliste): Wiederkehrregel als offene Laborfrage, nicht abgehakt.
- `docs/simpy-arbeitsplan.md`, Abschnitt „Projekttests für das SimPy-Modell“, T2: Wiederkehr bei 40 s ausdrücklich „als Testvorgabe“.
- MES `tblcarrier`: `LastResource` und `LastPosition` sind in allen Snapshots 0, Trägerpositionen werden nicht protokolliert (A8).
- MES `tblorderpos`: Die Werkstücke stehen bei Schritt 90 an RASS2 auf „started and pending“ (A9). Das zeigt nicht, ob sie warten oder kreisen.
- MES `tblstepdef`/`tblfinstep`: `TransportTime` überall 0 (Befundregister `ergebnisse/befundregister_snapshots_2026-11-09.csv`, Prüfregel „TransportTime = 0“).
- `MES_rendered.pdf` S. 3 (Workplans): Zeiten (Transport, Ausführung) könnten hinterlegt werden, „diese sind derzeit nicht gepflegt“. Abschnitt Controlling: Transportzeiten in den Stammdaten „nicht korrekt erfasst“.
- `Datenbank Inhalte.xlsx`, Blatt „Behälter“: `tblcarrier.LastResource` = „Letzte genutzte Ressource“. Das Feld ist vorgesehen, aber nicht gefüllt (A8).
- `EN_MES4_Manual.pdf`, Abschnitte Utilities/Carrier und Production Control: keine Regel für Werkstücke ohne Material.

**Regel, nach der sich der Zeitpunkt bestimmen lässt (als Modellgrundlage festgelegt, `docs/referenzpaket-team-c.md`, A08):** Laut `tbltopology` ist das Band eine geschlossene Schleife (A7). Dass `tbltopology` den Weg des Werkstückträgers beschreibt, bestätigt `EN_MES4_Manual.pdf` S. 52: Über die Topologie wird die Richtung des Carriers in der Ressource und die „following station“ festgelegt. Von RASS2 zurück zu RASS2 sind es 10 oder 13 Abschnitte, je nach Weg an Station 10 (siehe W2). Wiederkehr = Ankunftszeit + Umlaufzeit (Summe der Fahrzeiten dieser Abschnitte).

## 2. Boxinhalt und Verbrauch

L3 ist eine Szenario-Box. Reales Gegenstück: Zielbox 18 des Kommissionierauftrags 9179 für RASS2 am 09.11.2026.

| Komponente | Menge in L3 | Verbrauch P1.1 | Quelle |
|---|---|---|---|
| IoT analog PCB (PNo 813) | 3 | 1 | A1, A2 (`tblboxpos` Box 18), A4 (`tblparts`), A5 (`tblfinstepparameter` Schritt 100, Parameter 4 = 813) |
| IoT gyroscope (PNo 811) | 3 | 1 | A1, A2, A4, A5 (Schritt 110, Parameter 4 = 811) |
| Summe | 6 von 8 Boxplätzen | 2 | `tblboxdef` Box-Typ 29: 8 Positionen; `lieferungen.csv` L3: `positionen` = 6 |

**Verbrauch:** Jeder Montageschritt leert genau die Boxposition aus Parameter 2 (`SqlWrite` in `tblstepdef`, A6). Je Werkstück: Schritt 100 eine Position mit 813, Schritt 110 eine Position mit 811 (A5).

**Annahme „L3 enthält drei vollständige Sätze, je einen für P1.1, P1.2, P1.3“: passt.** In A2 sind die Positionen der Box 18 an RASS2 einzelnen Werkstücken zugeordnet: 9176.1 (813 bereits verbaut, 811 offen), 9178.1 (813 + 811), 9178.2 (813 + 811). Im MES ist jeder Satz **fest einem Werkstück zugeordnet**, nicht als gemeinsamer Vorrat.

**Präzisierung zur Frage in der README** („Trägt eine Box den vollständigen Materialsatz für alle vorgesehenen Werkstücke eines Auftrags an der Station?“): Die Box gehört zum **Kommissionierauftrag** (hier 9179), nicht zu einem Produktionsauftrag. Box 18 enthält je einen Satz für Werkstücke aus **zwei Produktionsaufträgen**: 9176.1 sowie 9178.1 und 9178.2. Antwort also: Eine Box trägt je einen vollständigen Satz für jedes Werkstück, das an dieser Station versorgt werden soll, auch über Produktionsaufträge hinweg. Für alle drei Lieferungen des Testlaufs belegt in `ergebnisse/verknuepfung_lieferungen_2026-11-09.csv` (PR zur Datenqualität). Dass L3 im Konkurrenzfall nur Sätze von P1 enthält, ist eine Szenarioannahme (Spalten `produktionsauftrag` und `saetze` in `lieferungen.csv`).

Gestützt durch:
- `MES_rendered.pdf` S. 3 (Utilities): Über die Verknüpfung zu `ONo` und `OPos` in `tblboxpos` „wird gekennzeichnet ob Material bereits für die Montage in einem Auftrag reserviert wurde“.
- Aufgabenstellung S. 2 (Definition im Teil von Team A): „Ein Materialsatz umfasst die gemeinsam bereitzustellenden Komponenten eines Montagevorgangs.“ und „Jeder Satz bleibt seiner Anforderung zugeordnet.“
- Aufgabenstellung S. 4 (Team C): „Boxinhalt, Liefermenge und Bereitstellungszeitpunkt sind vorgegeben und erfüllen die bestätigten Satz- und Boxregeln.“

Ableitung: Die Menge 1 Stück je Boxposition ergibt sich daraus, dass `tblboxpos` keine Mengenspalte hat und der Montageschritt eine ganze Position leert.

## 3. Testannahmen

Die folgenden Werte stehen nicht in den vorliegenden Unterlagen. Sie sind **Annahmen**, nicht vom Labor bestätigt. Seit 13.12.2026 sind sie als **Modellgrundlage des Teams** festgelegt ([`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), A08; Nachtrag oben).

> **⚠ ANNAHME W1 · Umlaufzeit = 150 s für RASS1, RASS2 und RASS3, Spanne 150–195 s** (je nach Weg an Station 10, W2)
> Begründung: 10 Bandabschnitte (W2a) bzw. 13 Bandabschnitte (W2b) laut `tbltopology` (A7) × 15 s. RASS1 (Station 2), RASS2 (4) und RASS3 (6) liegen in beiden Varianten auf derselben geschlossenen Schleife; eine Runde ist deshalb von jeder dieser Stationen aus gleich lang. Parameter: `ergebnisse/parametertabelle.csv`, `umlaufzeit_RASS1_bis_RASS3`. Die 15 s sind der Median der Übergangszeit zwischen benachbarten Stationen aus `tblfinstep` (A10).
> Einschränkung: Gemessen sind nur 3 der 10 Abschnitte (RASS1 → Messen, RASS2 → Kamera, RASS3 → Funktionstest); für die übrigen wird derselbe Wert übertragen. Die Messwerte enthalten das Anhalten an der nächsten Station; ein Werkstück, das nur vorbeifährt, ist eventuell schneller. Die Übergangszeiten (A10) sind nach Ausschluss von Übergängen über 1 h berechnet; das betrifft einen Übergang RASS3 → Funktionstest, der Median bleibt gleich (`ergebnisse/uebergangszeiten_stationen.csv`, PR zur Datenqualität).

> **⚠ ANNAHME W2 · Weg an Station 10 ungeklärt, zwei Varianten**
> - **W2a: direkt 10 → 11.** 10 Abschnitte, ≈ 150 s. Kürzester Weg; so bisher angenommen.
> - **W2b: über 8 und 9.** Laut `tbltopology` (A7) kommt der Werkstückträger von Station 7 auf **Band 2** von Station 10 an (`TargetPositionId` = 2). Von Band 2 gehen nur Abgänge zu 8 und zu 1 (`SourcePositionId` = 2). Der Abgang zu 11 liegt auf **Band 1** (`SourcePositionId` = 1), und Band 1 wird von Station 9 gespeist (9 → 10, `TargetPositionId` = 1). Station 10 hat den Topologie-Typ 3 „(1 P; 1 Out) + (1 P; 2 Out)“, also zwei Bänder, eins mit einem und eins mit zwei Abgängen. `EN_MES4_Manual.pdf` S. 52–53 beschreibt Position und Ausgang genau so als Band und Abzweig. Dann führt der Weg 7 → 10 → 8 → 9 → 10 → 11: **13 Abschnitte, ≈ 195 s**.
>
> Begründung für die Spanne: Beide Lesarten sind mit den Daten vereinbar. W2b passt besser zur Codierung der Topologie, ist aber nicht beobachtet; Trägerpositionen werden nicht protokolliert (A8). Bis zur Klärung werden W1 und der Testfall mit beiden Werten geführt.

> **⚠ ANNAHME W3 · Kein Vorstau vor RASS2; trifft ein Werkstück auf eine belegte Station, fährt es eine weitere Runde**
> Begründung: Konsequent zu Aufgabenstellung S. 5 und `README.md`, Abschnitt „Produktions- und Transportablauf“ („nicht automatisch ein vor der Station wartendes Werkstück“). Eine belegte Station ist laut Aufgabenstellung S. 5 eine eigene Verzögerungsursache.
> Hinweis: Laut Aufgabenstellung S. 5 bleiben „Montageprioritäten … vorgegeben“. Ob ein zurückkehrendes Werkstück Vorrang hat, wäre also ebenfalls vorzugeben, nicht vom Team zu wählen.

## 4. Testfall P1.1 unter W1–W3

Mit den Zeiten aus `data/testdaten/konkurrenz_2rass/werkstueckbedarf.csv` (Montage RASS2 121 s; P1.2 ab 436 s, P1.3 ab 572 s). Gerechnet für beide Umlaufzeiten der Spanne:

| t [s] bei 150 s (W2a) | t [s] bei 195 s (W2b) | Ereignis |
|---|---|---|
| 300 | 300 | P1.1 an RASS2, kein Material → verpasste Bearbeitung, Weiterfahrt |
| 378 | 378 | L3 an RASS2 (3 Sätze) |
| 436 | 436 | P1.2 an RASS2, Material da → Montage 436–557 |
| 450 | 495 | P1.1 kehrt zurück, RASS2 belegt → weitere Runde |
| 572 | 572 | P1.3 an RASS2 → Montage 572–693 |
| 600 | 690 | P1.1 kehrt zurück, RASS2 belegt → weitere Runde |
| 750 | 885 | P1.1 kehrt zurück, RASS2 frei → **Montage 750–871** bzw. **885–1006** |

P1.1 verliert damit 450 s bzw. 585 s, obwohl L3 nur 78 s zu spät war. Das Ergebnis hängt stark von W3 ab und davon, ob ein zurückkehrendes Werkstück Vorrang vor neu ankommenden hat.

## 5. Offene Punkte

1. ~~**Referenzpaket:** Liegt es vor oder wann kommt es?~~ Geklärt 12.12.2026: Das Referenzpaket sind die MES-Snapshots (Nachtrag oben).
2. **Umlaufzeit** (W1): als Modellgrundlage festgelegt (150 s, A08); im Labor messen, falls möglich.
3. **Weg an Station 10** (W2a oder W2b): **offen**; im Labor bestätigen. Das Modell nutzt W2a (A08). Entwurf der Frage:

   > Wir modellieren in Team C die Weiterfahrt eines Werkstücks, das an RASS2 kein Material vorfindet. Laut `tbltopology` kommt ein Träger von Station 7 (Funktionstest) auf Band 2 von Station 10 an; von dort führen Abgänge nur zu Station 8 und 1, der Abgang zu 11 liegt auf Band 1, das von 9 gespeist wird. Fährt ein Träger, der zurück zu RASS1/RASS2 soll, also über 8 → 9 → 10 → 11 (13 Abschnitte), oder direkt von 10 nach 11 (10 Abschnitte)? Und gibt es eine Umlaufzeit oder Bandgeschwindigkeit, mit der wir rechnen können?
4. **Vorstau und Reihenfolge an der Station** (W3): Gibt es einen Pufferplatz vor RASS2? Hat ein zurückkehrendes Werkstück Vorrang? Laut Aufgabenstellung vorgegeben, nicht Teamentscheidung. Das Ergebnis in Abschnitt 4 hängt stark davon ab. *Stand 14.12.2026:* Die Snapshots enthalten dazu keine Regel; das Team hat kein Vorstau (A08) und den Vorrang nach dem ursprünglichen Bedarfstermin (A09) als Modellgrundlage festgelegt ([`docs/referenzpaket-team-c.md`](referenzpaket-team-c.md), ⚠ ANNAHME). Im Labor bestätigen, falls möglich.
5. **Feste Zuordnung der Materialsätze zu Werkstücken** im Modell übernehmen: durch MES-Daten, MES-Doku und Aufgabenstellung gestützt (Abschnitt 2).

## 6. Kurzfassung für die README (Textbaustein)

*Stand 07.12.2026, nicht mehr aktuell:* Die Aussagen zum Referenzpaket sind durch den Nachtrag oben überholt.

```markdown
**Montage an RASS2 (Stand 07.12.2026, Details: docs/montage-rass2-boxinhalt-wiederkehr.md)**
- Boxinhalt RASS2: 3× IoT analog PCB (813) + 3× IoT gyroscope (811), ein Satz je Werkstück,
  im MES fest dem Werkstück zugeordnet. Verbrauch je Werkstück: 1× 813, 1× 811. Belegt durch MES-Daten.
- Bei Materialmangel fährt das Werkstück weiter (Aufgabenstellung S. 4/5). Die Wiederkehrregel soll
  laut Aufgabenstellung das Referenzpaket vorgeben; es liegt noch nicht vor.
- TESTANNAHMEN bis zum Referenzpaket: W1 Umlaufzeit 150–195 s, W2 Weg an Station 10 offen (direkt 10 -> 11 oder über 8 -> 9 -> 10),
  W3 kein Vorstau, bei belegter Station eine weitere Runde.
- Testfall P1.1: verpasste Bearbeitung bei 300 s, Montage erst bei 750 s (150 s) bzw. 885 s (195 s), weil RASS2 bei der Rückkehr zweimal belegt ist.
- Box gehört zum Kommissionierauftrag; je ein Satz pro Werkstück, auch aus verschiedenen Produktionsaufträgen.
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

#### A7 · `tbltopology`, Bandabschnitte um die Schleife RASS2 → RASS2

| SourceId | TargetId | SourcePositionId | ShuntId | TargetPositionId | von | nach |
|---:|---:|---:|---:|---:|:---|:---|
| 4 | 5 | 1 | 1 | 1 | CP-F-RASS-2 | CP-AM-CAM |
| 5 | 6 | 1 | 1 | 1 | CP-AM-CAM | CP-F-RASS-3 |
| 6 | 7 | 1 | 1 | 1 | CP-F-RASS-3 | CP-AM-FTEST |
| 7 | 10 | 1 | 1 | **2** | CP-AM-FTEST | CP-AM-MAN |
| 10 | 8 | **2** | 1 | 1 | CP-AM-MAN | CP-AM-iPICK |
| 10 | 1 | **2** | 2 | 2 | CP-AM-MAN | CP-F-ASRS32-P |
| 8 | 9 | 1 | 1 | 1 | CP-AM-iPICK | CP-AM-MAN |
| 9 | 10 | 1 | 1 | **1** | CP-AM-MAN | CP-AM-MAN |
| 10 | 11 | **1** | 1 | 1 | CP-AM-MAN | CP-AM-OUT |
| 11 | 12 | 1 | 1 | 1 | CP-AM-OUT | CP-AM-MAN |
| 12 | 13 | 1 | 1 | 1 | CP-AM-MAN | CP-AM-MAN |
| 13 | 2 | 1 | 1 | 1 | CP-AM-MAN | CP-F-RASS-1 |
| 2 | 3 | 1 | 1 | 1 | CP-F-RASS-1 | CP-AM-MEASURE |
| 3 | 4 | 1 | 1 | 1 | CP-AM-MEASURE | CP-F-RASS-2 |

`tblresource`: Station 10 hat `TopologyType` 3 = „(1 P; 1 Out) + (1 P; 2 Out)“ (`tbltopologytype`). Fett: die Positionen, aus denen sich Lesart W2b ergibt.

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
