"""Datenqualitätsanalyse der MES-Snapshots vom 09.11.2026: Befundregister, Lieferzeit-Proxy,
Übergangszeiten (A10) und Verknüpfungsprüfung Lieferung -> Auftrag -> Satz -> Station.

Ersetzt die bisher von Hand erstellten Werte durch ausführbare Prüfungen. Liest nur die
Snapshots, die NICHT ins Repo gehören (Passwörter). Ins Repo kommen nur die Ergebnisdateien.

Aufruf (aus dem Projektordner):
  python -m src.datenqualitaet_snapshots <Ordner mit den 6 Snapshots (.sql oder .sqlite)> [--schreiben]

Ohne --schreiben werden die Ergebnisse nur mit den vorhandenen Dateien verglichen.
Mit --schreiben entstehen:
  ergebnisse/befundregister_snapshots_2026-11-09.csv
  ergebnisse/lieferzeit_proxy_kommissionierauftraege.csv
  ergebnisse/uebergangszeiten_stationen.csv
  ergebnisse/verknuepfung_lieferungen_2026-11-09.csv
"""
import argparse
import csv
import sqlite3
import tempfile
from pathlib import Path

import pandas as pd

from .db import PROJEKT

ERG = PROJEKT / "ergebnisse"
LETZTER = "1557"                    # Snapshot 15:57 „production finished“ (enthält die ganze Historie)
MAX_SCHRITT = 3600                  # s, Schritte länger als 1 h gelten als Ausreißer (Register: „Dauer > 1 h“)
RASS = {2: "RASS1", 4: "RASS2", 6: "RASS3"}
PRODUKT = 1000
TESTLAUF_KOMM = {9177: "RASS1", 9179: "RASS2", 9180: "RASS3"}
TESTLAUF_PROD = (9176, 9178)
REGISTER_SPALTEN = ["Tabelle", "Prüfregel", "geprüfte Datensätze", "auffällig", "Anteil",
                    "Beispielreferenz", "Behandlung", "Modellfolge"]


# ---------- Laden ----------
def oeffne(pfad):
    """Snapshot als SQLite-Verbindung; .sql wird ohne DB-Server in eine temporäre SQLite umgewandelt."""
    pfad = Path(pfad)
    if pfad.suffix == ".sqlite":
        return sqlite3.connect(pfad)
    from .dump_zu_sqlite import lade_dump, schreibe_sqlite
    ziel = Path(tempfile.mkdtemp()) / (pfad.stem + ".sqlite")
    schreibe_sqlite(*lade_dump(pfad), ziel)
    return sqlite3.connect(ziel)


def snapshots(ordner):
    """{'1516': Verbindung, …} – Schlüssel = Uhrzeit im Dateinamen; .sqlite hat Vorrang vor .sql."""
    dateien = {}
    for p in sorted(Path(ordner).iterdir()):
        if p.suffix in (".sql", ".sqlite") and "2026.11.09_" in p.name:
            zeit = p.name.split("2026.11.09_")[1][:4]
            if zeit not in dateien or p.suffix == ".sqlite":
                dateien[zeit] = p
    return {z: oeffne(p) for z, p in dateien.items()}


def q(con, sql):
    return pd.read_sql(sql, con)


def zeile(tabelle, regel, n, auff, beispiel, behandlung, folge):
    anteil = "" if n in ("", 0) or auff == "" else f"{auff / n:.4f}"
    return dict(zip(REGISTER_SPALTEN, [tabelle, regel, n, auff, anteil, beispiel, behandlung, folge]))


def mit_zeiten(st):
    ok = st.Start.notna() & st.End.notna() & (st.Start != "") & (st.End != "")
    st = st[ok].copy()
    st["s"], st["e"] = pd.to_datetime(st.Start), pd.to_datetime(st.End)
    st["dauer"] = (st.e - st.s).dt.total_seconds()
    return st


# ---------- Befundregister ----------
def register(con, snaps):
    r = []
    st = q(con, "select * from tblfinstep")
    n = len(st)
    t = mit_zeiten(st)
    nz = len(t)

    fehlt = n - nz
    r.append(zeile("tblfinstep", "Start oder End fehlt", n, fehlt,
                   "ONo 8345 Pos 1 Schritt 20 ('start a robot programm 9-PartT')", "ausschließen",
                   "nicht ausgeführte Schritte, v. a. anderer Arbeitspläne (z. B. WPNo 29652, 6502); ausschließen"))
    r.append(zeile("tblfinstep", "End vor Start (negative Dauer)", nz, int((t.dauer < 0).sum()),
                   "ONo 8179 Pos 1 (2025-06-11)", "ausschließen", "keine"))
    r.append(zeile("tblfinstep", "Dauer > 1 h", nz, int((t.dauer > MAX_SCHRITT).sum()),
                   "ONo 8394 Pos 1 Schritt 30 (3,1 h)", "als Ausreißer markieren", "nicht für Parameter verwenden"))
    r.append(zeile("tblfinstep", "ResourceID = 0", n, int((st.ResourceID == 0).sum()),
                   "'dummy step for skipping'", "ausschließen bzw. nicht als Station werten",
                   "keine Ressource zuordenbar"))
    sd = q(con, "select TransportTime from tblstepdef")
    r.append(zeile("tblstepdef", "TransportTime = 0", len(sd), int((sd.TransportTime == 0).sum()),
                   "alle Schrittdefinitionen", "Fahrzeiten extern messen/annehmen", "Fahrzeit-Parameter fehlen vollständig"))
    r.append(zeile("tblfinstep", "TransportTime = 0", n, int((st.TransportTime == 0).sum()),
                   "alle ausgeführten Schritte", "wie oben", "wie oben"))

    box = st[st.OpNo == 215]
    boxz = t[t.OpNo == 215]
    r.append(zeile("tblfinstep", "'store box to target' mit Dauer 0 s (nur Schritte mit Start und End)",
                   len(boxz), int((boxz.dauer == 0).sum()),
                   f"ONo 9177 Pos 1 (15:17:44); {len(box) - len(boxz)} von {len(box)} Schritten ohne Zeitstempel",
                   "als Buchungsereignis interpretieren", "keine Fahrtdauer messbar; Rest max. 20 s"))

    # Soll (tblresourceoperation) gegen Ist-Median (WPNo 1000 an RASS)
    ro = q(con, "select ResourceID, OpNo, WorkingTime from tblresourceoperation")
    ist = t[(t.WPNo == PRODUKT) & t.ResourceID.isin(RASS)].groupby(["ResourceID", "OpNo"]).dauer.median().reset_index()
    j = ist.merge(ro, on=["ResourceID", "OpNo"])
    j["faktor"] = j.dauer / j.WorkingTime
    r.append(zeile("tblresourceoperation vs. tblfinstep",
                   "Ist-Median mehr als 3-mal so hoch wie Soll-Bearbeitungszeit (RASS, WPNo 1000; Paare Ressource/Operation)",
                   len(j), int((j.faktor > 3).sum()), "RASS2 OpNo 324: Soll 10 s, Ist-Median 39 s",
                   "Ist-Zeiten aus tblfinstep verwenden", "Planzeiten unbrauchbar"))

    plan = st[st.PlannedStart.notna() & st.PlannedEnd.notna() & (st.PlannedStart != "") & (st.PlannedEnd != "")]
    pd_ = (pd.to_datetime(plan.PlannedEnd) - pd.to_datetime(plan.PlannedStart)).dt.total_seconds()
    r.append(zeile("tblfinstep", "Plandauer (PlannedEnd - PlannedStart) = 0 s", len(plan), int((pd_ == 0).sum()),
                   f"Median {pd_.median():.0f} s, max {pd_.max():.0f} s", "nicht verwenden", "Planzeiten ohne Aussage"))

    # Robotino-Busy-Intervalle: von Busy=1 bis zur nächsten Meldung mit Busy=0
    mr = q(con, "select ResourceID, TimeStamp, Busy, ID from tblmachinereport where ResourceID between 20 and 25 "
                "order by ResourceID, TimeStamp, ID")
    mr["t"] = pd.to_datetime(mr.TimeStamp)
    iv = []
    for rid, g in mr.groupby("ResourceID"):
        start = None
        for zt, b in zip(g.t, g.Busy):
            if b == 1 and start is None:
                start = zt
            elif b == 0 and start is not None:
                iv.append((rid, (zt - start).total_seconds()))
                start = None
    iv = pd.DataFrame(iv, columns=["rid", "d"])
    r.append(zeile("tblmachinereport", "Robotino-Busy-Intervall > 1 h (Intervall = Busy 1 bis nächste Meldung Busy 0)",
                   len(iv), int((iv.d > 3600).sum()), f"Robotino 23: {iv.d.max() / 86400:.1f} Tage busy",
                   "bereinigen", "Status-Log nur grob nutzbar"))

    tag = mr[mr.TimeStamp.astype(str).str.startswith("2026-11-09")]
    letzte = tag.groupby("ResourceID").t.max()
    ohne = [rid for rid, zt in letzte.items() if zt <= pd.Timestamp("2026-11-09 11:33:59")]
    r.append(zeile("tblmachinereport", "Robotino ohne Meldung am 09.11. nach 11:33", len(letzte), len(ohne),
                   "Robotinos " + "–".join(map(str, (min(ohne), max(ohne)))) if ohne else "",
                   "vom Team am 25.11.2026 als plausibel bewertet; ANNAHME, nicht im Labor bestätigt",
                   "2 aktive Fahrzeuge im Modell"))
    r.append(zeile("tblfinstep", "Robotino in Transportschritten nicht erfasst (ResourceID = Zielstation)", len(box),
                   int((~box.ResourceID.between(20, 25)).sum()), "OpNo 215", "Lücke ausweisen",
                   "Fahrzeugzuordnung nicht rekonstruierbar"))

    # ---- neu (K2): Schlüssel, Status, Referenzen, Mehrfachzählung, Mengen ----
    dup = st.duplicated(["ONo", "OPos", "StepNo"], keep=False)
    r.append(zeile("tblfinstep", "Schlüssel (ONo, OPos, StepNo) doppelt", n, int(dup.sum()),
                   _bsp(st[dup], ["ONo", "OPos", "StepNo"]), "keine Bereinigung nötig" if not dup.any() else "prüfen",
                   "Schritte eindeutig zuordenbar" if not dup.any() else "Mehrfachzählung möglich"))
    fo, fop = q(con, "select * from tblfinorder"), q(con, "select * from tblfinorderpos")
    for tab, df, key in (("tblfinorder", fo, ["ONo"]), ("tblfinorderpos", fop, ["ONo", "OPos"])):
        d = df.duplicated(key, keep=False)
        r.append(zeile(tab, f"Schlüssel ({', '.join(key)}) doppelt", len(df), int(d.sum()), _bsp(df[d], key),
                       "keine Bereinigung nötig" if not d.any() else "prüfen", "keine" if not d.any() else "prüfen"))

    for tab, df in (("tblfinorder", fo), ("tblfinorderpos", fop)):
        w = df[(df.State == 100) & (df.End.isna() | (df.End == ""))]
        r.append(zeile(tab, "Status 100 (finished), aber kein End-Zeitpunkt", len(df), len(w), _bsp(w, ["ONo"]),
                       "keine Bereinigung nötig" if w.empty else "ausschließen", "keine" if w.empty else "Durchlaufzeit nicht bestimmbar"))
    nicht100 = fop[fop.State != 100]
    r.append(zeile("tblfinorderpos", "abgeschlossene Position mit Status ungleich 100", len(fop), len(nicht100),
                   _bsp(nicht100, ["ONo", "OPos", "State"]) + f"; davon WPNo 1000: {int((nicht100.WPNo == PRODUKT).sum())}",
                   "State 99 = Error (tblstates): als Abbruch werten, nicht als fertig zählen",
                   "Einfluss auf Montagedauern prüfen" if len(nicht100) else "keine"))

    keys = set(zip(fop.ONo, fop.OPos))
    ohne_pos = st[[(a, b) not in keys for a, b in zip(st.ONo, st.OPos)]]
    r.append(zeile("tblfinstep -> tblfinorderpos", "Schritt ohne zugehörige Auftragsposition", n, len(ohne_pos),
                   _bsp(ohne_pos, ["ONo", "OPos"]), "ausschließen" if len(ohne_pos) else "keine Bereinigung nötig",
                   "fehlende Referenz" if len(ohne_pos) else "keine"))
    ohne_auf = fop[~fop.ONo.isin(fo.ONo)]
    r.append(zeile("tblfinorderpos -> tblfinorder", "Position ohne zugehörigen Auftrag", len(fop), len(ohne_auf),
                   _bsp(ohne_auf, ["ONo"]), "ausschließen" if len(ohne_auf) else "keine Bereinigung nötig",
                   "fehlende Referenz" if len(ohne_auf) else "keine"))
    res = q(con, "select ResourceID from tblresource")
    ohne_res = st[(st.ResourceID != 0) & ~st.ResourceID.isin(res.ResourceID)]
    r.append(zeile("tblfinstep -> tblresource", "ResourceID nicht in den Stammdaten (ohne 0)", n, len(ohne_res),
                   _bsp(ohne_res, ["ResourceID"]), "ausschließen" if len(ohne_res) else "keine Bereinigung nötig",
                   "fehlende Referenz" if len(ohne_res) else "keine"))

    # Mehrfachzählung bei der Verknüpfung Schritt -> Position
    m = st.merge(fop[["ONo", "OPos"]], on=["ONo", "OPos"], how="left", indicator=True)
    r.append(zeile("tblfinstep x tblfinorderpos", "Verknüpfung erzeugt mehr Zeilen als Schritte (Mehrfachzählung)", n,
                   len(m) - n, "", "keine Bereinigung nötig" if len(m) == n else "Schlüssel prüfen", "keine"))

    # Reservierungen und Boxen in allen Snapshots (Bestand ist nur als Momentaufnahme vorhanden)
    bdef = q(con, "select BoxPNo, PosCount from tblboxdef")
    reserv, ohne_ref, voll, doppelt, menge, bp_n, boxen_n, buf_n = 0, [], [], [], [], 0, 0, 0
    for z, c in sorted(snaps.items()):
        bp = q(c, "select * from tblboxpos")
        bp_n += len(bp)
        auf = set(q(c, "select ONo from tblorder").ONo) | set(q(c, "select ONo from tblfinorder").ONo)
        rv = bp[bp.ONo != 0]
        reserv += len(rv)
        ohne_ref += [f"{z}: Box {b} Pos {p} ONo {o}" for b, p, o in zip(rv.BoxId, rv.BoxPos, rv.ONo) if o not in auf]
        je_box = bp[bp.PNo != 0].groupby(["BoxPNo", "BoxId"]).size().reset_index(name="belegt").merge(bdef, on="BoxPNo")
        boxen_n += len(je_box)
        voll += [f"{z}: Box {b}" for b, u, k in zip(je_box.BoxId, je_box.belegt, je_box.PosCount) if u > k]
        buf = q(c, "select * from tblbufferpos")
        buf_n += len(buf)
        mitbox = buf[buf.BoxID != 0]
        doppelt += [f"{z}: Box {b}" for b in mitbox.BoxID[mitbox.BoxID.duplicated()]]
        menge += [f"{z}: Res {a} Puffer {b} Pos {c_}" for a, b, c_, qn, qm in
                  zip(buf.ResourceId, buf.BufNo, buf.BufPos, buf.Quantity, buf.QuantityMax)
                  if qn < 0 or (qm > 0 and qn > qm)]
    r.append(zeile("tblboxpos -> tblorder/tblfinorder", "Reservierung (ONo ungleich 0) ohne zuordenbaren Auftrag (6 Snapshots)",
                   reserv, len(ohne_ref), "; ".join(ohne_ref[:3]),
                   "nicht als freien Bestand werten (Aufgabenstellung S. 2)" if ohne_ref else "keine Bereinigung nötig",
                   "ungeklärte Reservierung" if ohne_ref else "keine"))
    r.append(zeile("tblboxpos vs. tblboxdef", "Box mit mehr belegten Positionen als PosCount (6 Snapshots)", boxen_n, len(voll),
                   "; ".join(voll[:3]), "prüfen" if voll else "keine Bereinigung nötig", "keine" if not voll else "Boxkapazität unklar"))
    r.append(zeile("tblbufferpos", "Box auf mehreren Pufferplätzen gleichzeitig (Doppelzählung, 6 Snapshots)", buf_n, len(doppelt),
                   "; ".join(doppelt[:3]), "bei Bestandszählung den Eintrag mit älterem Zeitstempel verwerfen" if doppelt else "keine Bereinigung nötig",
                   "keine" if not doppelt else "Bestand doppelt gezählt (veralteter Eintrag auf einem Robotino)"))
    r.append(zeile("tblbufferpos", "Menge negativ oder über QuantityMax (6 Snapshots)", buf_n, len(menge),
                   "; ".join(menge[:3]), "prüfen" if menge else "keine Bereinigung nötig", "keine" if not menge else "Mengen unplausibel"))

    # Montagedauer RASS1: Durchläufe anderer Arbeitsplanvarianten
    mo = t[t.ResourceID.isin(RASS) & t.OpNo.isin([320, 321, 322, 323, 324, 325, 420]) & (t.dauer >= 0) & (t.dauer <= MAX_SCHRITT)]
    g = mo.groupby(["ONo", "OPos", "ResourceID"]).agg(WPNo=("WPNo", "first"), p=("OpNo", lambda x: (x == 320).any()),
                                                       v=("OpNo", lambda x: (x == 321).any())).reset_index()
    g1 = g[g.p & g.v & (g.ResourceID == 2)]
    r.append(zeile("tblfinstep (RASS1)", "Montagedurchlauf gehört nicht zu WPNo 1000 (andere Arbeitsplanvariante)",
                   len(g1), int((g1.WPNo != PRODUKT).sum()),
                   "WPNo 1002: Median 2955 s (Lücken innerhalb der Station); WPNo 1000, ONo 8604 Pos 2: 1282 s (ein langer Schritt)",
                   "nur WPNo 1000 (Produkt des Testlaufs) verwenden; Median statt Mittelwert",
                   "RASS1 136 s (Q1–Q3 134–156 s); Q3 als obere Variante für Sensitivität"))
    return r


def zusatzzeilen(vk):
    """Zeilen ohne eigene Datenprüfung: Annahmen der Testdatensätze, manuelle Stichprobe, Lücken.
    Die Zahlen sind Anzahl betroffener Objekte (z. B. Lieferungen, Fahrzeuge), nicht Datensätze."""
    ohne_beleg = int((vk.beleg_snapshot == "kein Snapshot").sum())
    return [
        zeile("Stichprobe (manuell)", "Box 18 (L9179, RASS2) über 6 Snapshots von Hand verfolgt: Inhalt, Reservierung je "
              "Werkstück, Verbrauch je Montageschritt (Boxpositionen)", 6, 0,
              "Auszüge A1–A9 in docs/montage-rass2-boxinhalt-wiederkehr.md (PR #5)", "keine Bereinigung nötig",
              "je Werkstück ein Satz (1× 813, 1× 811), im MES fest dem Werkstück zugeordnet; Box gehört zum Kommissionierauftrag"),
        zeile("tblfinstepparameter / tblboxpos", "Verknüpfung Lieferung -> Werkstück -> Boxposition an der Zielstation "
              "(Testlauf, Werkstück × Station) ohne bestätigenden Box-Snapshot", len(vk), ohne_beleg,
              "ergebnisse/verknuepfung_lieferungen_2026-11-09.csv; RASS1 und RASS3 ohne Teilenummer im Schrittparameter",
              "Verknüpfung über Schrittparameter (Parameter 2 = Boxposition) verwenden",
              "Satzzuordnung für alle 3 Lieferungen bestimmbar, für L9179 vollständig belegt"),
        zeile("tblboxpos", "Satzzuordnung historischer Kommissionieraufträge nicht rekonstruierbar (Boxinhalte nur als "
              "Momentaufnahme)", 229, 226, "MES_database_snapschots/Readme.md: Änderungen werden nicht persistiert",
              "Lücke ausweisen; nur Testlauf 09.11. verknüpft", "Satzregeln nur am Testlauf belegt"),
        zeile("Testdatensatz fahrzeiten.csv", "Fahrzeit PICKSORT <-> RASS nicht im MES (TransportTime = 0) – Annahme nötig",
              229, 229, "Median Box fertig -> gebucht: RASS1 123 s, RASS2 132 s, RASS3 141 s "
              "(lieferzeit_proxy_kommissionierauftraege.csv)", "ANNAHME: Median je Station als Fahrzeit, symmetrisch",
              "enthält Warten auf Fahrzeug und Übergabe -> eher Obergrenze; in Sensitivitätsanalyse variieren"),
        zeile("Testdatensatz fahrzeuge.csv", "Startposition der Robotinos nicht protokolliert", 2, 2,
              "Robotinos 24 und 25", "ANNAHME: Start an PICKSORT", "beeinflusst nur die erste Leerfahrt"),
        zeile("Testdatensatz fahrzeiten.csv", "Beladen/Entladen nicht getrennt messbar", 3, 3,
              "'store box to target' Dauer 0 s (L9177, L9179, L9180)", "ANNAHME: in Fahrzeit enthalten",
              "in Simulation Beladen/Entladen = 0 s oder Fahrzeit entsprechend kürzen"),
        zeile("Testdatensatz lieferungen.csv", "Vorlaufende Transporte (Leerbox ASRS20 -> PICKSORT, Quellboxen) nicht als "
              "Ereignis protokolliert", 3, 3, "Box 3 auf Robotino 25 um 15:21:46 (nur Snapshot)",
              "nicht modelliert, Lücke ausweisen", "Fahrzeugauslastung im Modell eher zu niedrig"),
        zeile("Testdatensatz werkstueckbedarf.csv", "Materialwartezeit nicht direkt messbar", 9, 9,
              "9178.2 RASS2: 1017 s zwischen Messen-Ende und Montagestart",
              "als 'warten_bis_start' ausgewiesen, enthält Bandfahrt und Warten hinter anderen Werkstücken",
              "nur als Obergrenze der Materialwartezeit verwenden"),
        zeile("Testdatensatz konkurrenz_2rass", "Kein Fall mit gleichzeitig konkurrierenden Stationen in den MES-Daten "
              "(Lieferungen am 09.11. nacheinander)", 4, 4,
              "L3 (RASS2) wartet auf Fahrzeug, während L2 (RASS1, Vorrat) gefahren wird",
              "SZENARIOANNAHME: Bereitstellungs- und Ankunftszeiten gesetzt, Dauern aus Parametertabelle",
              "Ergebnisse dieses Falls nur als Modelltest, nicht als Aussage über die reale Anlage"),
    ]


def _bsp(df, cols, k=3):
    return "; ".join(" ".join(f"{c} {v}" for c, v in zip(cols, row)) for row in df[cols].head(k).itertuples(index=False))


# ---------- Lieferzeit-Proxy ----------
def proxy(con):
    t = mit_zeiten(q(con, "select ONo, OpNo, ResourceID, Start, End from tblfinstep where OpNo in (215, 220)"))
    prep = t[t.OpNo == 220].groupby("ONo").agg(prep_start=("s", "min"), prep_end=("e", "max"))
    store = t[(t.OpNo == 215) & t.ResourceID.isin(RASS)].groupby("ONo").agg(store=("s", "max"), res=("ResourceID", "first"))
    p = prep.join(store, how="inner").reset_index()
    p["liefer_s"] = (p.store - p.prep_end).dt.total_seconds()
    p["komm_s"] = (p.prep_end - p.prep_start).dt.total_seconds()
    for c in ("prep_start", "prep_end", "store"):
        p[c] = p[c].dt.strftime("%Y-%m-%d %H:%M:%S")
    return p[["ONo", "prep_start", "prep_end", "store", "res", "liefer_s", "komm_s"]].sort_values("ONo")


# ---------- Übergangszeiten (A10) ----------
def _kennzahlen(x):
    return {"median_s": x.median(), "q1_s": x.quantile(.25), "q3_s": x.quantile(.75),
            "min_s": x.min(), "p05_s": x.quantile(.05), "p10_s": x.quantile(.10)}


def uebergaenge(con):
    """Übergangszeiten Ende Station a -> Start Station b je Auftragsposition (A10).

    Ergänzung 14.12.2026 für die Gegenprüfung von Referenzpaket A07 (docs/gegenpruefung-m5.md):
    Wege RASS1 -> RASS2 und RASS2 -> RASS3 über zwei Abschnitte sowie Verweildauer an Messen und
    Kamera. Die Wege RASS -> RASS enthalten Materialwartezeit; Minimum und 5-%-Quantil zeigen den
    kürzesten beobachteten Weg."""
    t = mit_zeiten(q(con, f"select ONo, OPos, ResourceID, Start, End from tblfinstep where WPNo={PRODUKT} and ResourceID > 0"))
    g = t.groupby(["ONo", "OPos", "ResourceID"]).agg(s=("s", "min"), e=("e", "max")).reset_index()
    namen = {2: "RASS1", 3: "Messen", 4: "RASS2", 5: "Kamera", 6: "RASS3", 7: "Funktionstest"}
    wartezeit = "nein (enthält Wartezeit auf Material)"
    untere_grenze = "nein (enthält Wartezeit auf Material); min_s und p05_s als kürzester Weg (A07)"
    out = []
    for a, b, verwendbar in [(2, 3, "ja"), (4, 5, "ja"), (6, 7, "ja"), (3, 4, wartezeit), (5, 6, wartezeit),
                             (2, 4, untere_grenze), (4, 6, untere_grenze)]:
        A = g[g.ResourceID == a].set_index(["ONo", "OPos"])
        B = g[g.ResourceID == b].set_index(["ONo", "OPos"])
        x = (B.s - A.e).dropna().dt.total_seconds()
        roh = len(x)
        x = x[(x >= 0) & (x <= MAX_SCHRITT)]
        out.append({"abschnitt": f"{namen[a]} -> {namen[b]}", "von": a, "nach": b, "n_roh": roh, "n": len(x),
                    "ausgeschlossen_ueber_1h": roh - len(x), **_kennzahlen(x), "verwendbar": verwendbar})
    for r in (3, 5):
        x = g[g.ResourceID == r]
        x = (x.e - x.s).dropna().dt.total_seconds()
        roh = len(x)
        x = x[(x >= 0) & (x <= MAX_SCHRITT)]
        out.append({"abschnitt": f"Verweildauer {namen[r]}", "von": r, "nach": r, "n_roh": roh, "n": len(x),
                    "ausgeschlossen_ueber_1h": roh - len(x), **_kennzahlen(x),
                    "verwendbar": "ja (Start bis Ende an der Station, A07 blendet sie aus)"})
    spalten = ["abschnitt", "von", "nach", "n_roh", "n", "ausgeschlossen_ueber_1h", "median_s", "q1_s", "q3_s",
               "verwendbar", "min_s", "p05_s", "p10_s"]
    return pd.DataFrame(out)[spalten]


# ---------- K3: Lieferung -> Auftrag -> Position -> Schritt -> Satz -> Station ----------
def verknuepfung(con, snaps):
    """Für die drei Lieferungen des Testlaufs: welche Produktionspositionen haben an der Zielstation
    Teile aus Boxpositionen verbraucht (tblfinstepparameter, Parameter 2 = BoxPos, Parameter 4 = PNo),
    und bestätigt die Box-Reservierung in einem Snapshot (tblboxpos ONo/OPos) diese Zuordnung?"""
    sd = q(con, f"select StepNo, ResourceID, Description, SqlWrite from tblstepdef where WPNo={PRODUKT}")
    verbrauch = sd[sd.SqlWrite.fillna("").str.contains("tblBoxPos.PNo = 0")]
    par = q(con, f"select ONo, OPos, StepNo, ParameterNo, Parameter from tblfinstepparameter where WPNo={PRODUKT} "
                 f"and ONo in {TESTLAUF_PROD} and ParameterNo in (2, 4)")
    par = par.pivot_table(index=["ONo", "OPos", "StepNo"], columns="ParameterNo", values="Parameter", aggfunc="first").reset_index()
    par = par.merge(verbrauch[["StepNo", "ResourceID", "Description"]], on="StepNo")
    # Box-Reservierungen auf Produktionspositionen aus allen Snapshots
    belege = []
    for z, c in sorted(snaps.items()):
        bp = q(c, f"select BoxId, BoxPos, ONo, OPos, PNo from tblboxpos where ONo in {TESTLAUF_PROD} and PNo <> 0")
        buf = q(c, "select ResourceId, BoxID from tblbufferpos where BoxID <> 0")
        bp = bp.merge(buf.rename(columns={"BoxID": "BoxId"}), on="BoxId", how="left")
        for row in bp.itertuples(index=False):
            belege.append({"snapshot": z, "BoxId": row.BoxId, "BoxPos": row.BoxPos, "ONo": row.ONo, "OPos": row.OPos,
                           "PNo": row.PNo, "station": RASS.get(row.ResourceId, "")})
    belege = pd.DataFrame(belege)
    out = []
    for komm, station in TESTLAUF_KOMM.items():
        rid = {v: k for k, v in RASS.items()}[station]
        p = par[par.ResourceID == rid]
        for (ono, opos), g in p.groupby(["ONo", "OPos"]):
            pnos = sorted(str(int(x)) for x in g[4].dropna()) if 4 in g else []
            boxpos = sorted(int(x) for x in g[2].dropna())
            b = belege[(belege.ONo == ono) & (belege.OPos == opos) & (belege.station == station)] if len(belege) else belege
            out.append({"lieferung": f"L{komm}", "kommissionierauftrag": komm, "zielstation": station,
                        "produktionsauftrag": ono, "position": opos,
                        "schritte": ",".join(map(str, sorted(g.StepNo))), "boxpositionen": ",".join(map(str, boxpos)),
                        "pno_aus_schrittparameter": ",".join(pnos) or "nicht im Schrittparameter",
                        "beleg_snapshot": ",".join(sorted(set(b.snapshot))) if len(b) else "kein Snapshot",
                        "box": ",".join(map(str, sorted(set(b.BoxId)))) if len(b) else ""})
    return pd.DataFrame(out)


# ---------- Vergleich und Ausgabe ----------
def vergleiche_register(neu):
    pfad = ERG / "befundregister_snapshots_2026-11-09.csv"
    alt = list(csv.DictReader(open(pfad, encoding="utf-8-sig"), delimiter=";")) if pfad.exists() else []
    print("\n=== Befundregister: alt -> neu (geprüft / auffällig) ===")
    for z in neu:
        treffer = [a for a in alt if a["Prüfregel"].split(" (")[0][:25] == z["Prüfregel"].split(" (")[0][:25]
                   and a["Tabelle"] == z["Tabelle"]]
        if treffer:
            a = treffer[0]
            alt_n = a["geprüfte Datensätze"]
            alt_a = a["auffällig"].split(".")[0]
            gleich = str(z["geprüfte Datensätze"]) == alt_n and str(z["auffällig"]) == alt_a
            print(f"{'gleich ' if gleich else 'ANDERS '} {z['Tabelle'][:30]:30s} {z['Prüfregel'][:55]:55s} "
                  f"{alt_n}/{alt_a or '–'} -> {z['geprüfte Datensätze']}/{z['auffällig']}")
        else:
            print(f"NEU     {z['Tabelle'][:30]:30s} {z['Prüfregel'][:55]:55s} -> {z['geprüfte Datensätze']}/{z['auffällig']}")


def vergleiche_proxy(neu):
    alt = pd.read_csv(ERG / "lieferzeit_proxy_kommissionierauftraege.csv")
    j = alt.merge(neu, on="ONo", how="outer", suffixes=("_alt", "_neu"), indicator=True)
    nur_alt, nur_neu = (j._merge == "left_only").sum(), (j._merge == "right_only").sum()
    beide = j[j._merge == "both"]
    abw = beide[(beide.liefer_s_alt != beide.liefer_s_neu) | (beide.komm_s_alt != beide.komm_s_neu)]
    print(f"\n=== Lieferzeit-Proxy: alt {len(alt)}, neu {len(neu)}, nur alt {nur_alt}, nur neu {nur_neu}, "
          f"abweichende Werte {len(abw)} ===")
    if len(abw):
        print(abw[["ONo", "liefer_s_alt", "liefer_s_neu", "komm_s_alt", "komm_s_neu"]].head(10).to_string(index=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ordner", type=Path, help="Ordner mit den Snapshots vom 09.11.2026 (.sql oder .sqlite)")
    ap.add_argument("--schreiben", action="store_true", help="Ergebnisdateien in ergebnisse/ schreiben")
    args = ap.parse_args()
    snaps = snapshots(args.ordner)
    con = snaps[LETZTER]
    prx, ueb, vk = proxy(con), uebergaenge(con), verknuepfung(con, snaps)
    reg = register(con, snaps) + zusatzzeilen(vk)
    vergleiche_register(reg)
    vergleiche_proxy(prx)
    print("\n=== Übergangszeiten (A10) ===")
    print(ueb.to_string(index=False))
    print("\n=== Verknüpfung Lieferung -> Auftrag -> Position -> Schritt -> Box -> Station ===")
    print(vk.to_string(index=False))
    if args.schreiben:
        with open(ERG / "befundregister_snapshots_2026-11-09.csv", "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=REGISTER_SPALTEN, delimiter=";", lineterminator="\n")
            w.writeheader()
            w.writerows(reg)
        prx.to_csv(ERG / "lieferzeit_proxy_kommissionierauftraege.csv", index=False)
        ueb.to_csv(ERG / "uebergangszeiten_stationen.csv", sep=";", index=False, encoding="utf-8-sig")
        vk.to_csv(ERG / "verknuepfung_lieferungen_2026-11-09.csv", sep=";", index=False, encoding="utf-8-sig")
        print("\nGeschrieben nach", ERG)


if __name__ == "__main__":
    main()
