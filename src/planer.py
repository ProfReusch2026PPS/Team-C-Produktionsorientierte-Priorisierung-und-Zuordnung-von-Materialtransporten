"""Zuordnungsregeln: Welche bereitstehende Lieferung übernimmt welches freie Fahrzeug?

Jede Regel bekommt den zum Entscheidungszeitpunkt bekannten Zustand und gibt eine
Liste von (fahrzeug_id, lieferung) zurück. Die Regeln kennen die Simulation nicht,
sie sind also auch unabhängig davon aufrufbar und testbar.
"""
from collections import Counter
from itertools import permutations

KOMPONENTEN_JE_SATZ = {
    "RASS1": ("800", "814"),
    "RASS2": ("813", "811"),
    "RASS3": ("831",),
}


def leerfahrt(fz_pos, lieferung, fahrzeit):
    return fahrzeit(fz_pos, lieferung["abholort"])


def regel_fifo(freie, offene, fahrzeit, jetzt, zustand=None):
    """Referenzregel 1: Lieferungen in Eingangsfolge, jeweils freies Fahrzeug mit kürzester Leerfahrt."""
    freie = dict(freie)  # {fz_id: position}
    zuordnung = []
    for lf in sorted(offene, key=lambda l: (l["bereit"], l["id"])):
        if not freie:
            break
        fz = min(freie, key=lambda f: (leerfahrt(freie[f], lf, fahrzeit), f))  # Gleichstand: kleinere ID
        zuordnung.append((fz, lf))
        del freie[fz]
    return zuordnung


def regel_gesamt(freie, offene, fahrzeit, jetzt, zustand=None, max_kandidaten=7):
    """Referenzregel 2: gemeinsame Zuordnung mit minimaler gesamter Leerfahrtdauer.

    Vollständige Enumeration aller Zuordnungen. Das ist nur für kleine Fälle machbar;
    deshalb werden höchstens max_kandidaten (älteste) Lieferungen betrachtet.
    Für größere Fälle wäre z. B. die Ungarische Methode passend (scipy.optimize.linear_sum_assignment).
    """
    fz_ids = sorted(f for f, _ in freie)
    pos = dict(freie)
    kandidaten = sorted(offene, key=lambda l: (l["bereit"], l["id"]))[:max_kandidaten]
    k = min(len(fz_ids), len(kandidaten))
    if k == 0:
        return []
    beste, beste_kosten = None, float("inf")
    for fz_auswahl in permutations(fz_ids, k):
        for lf_auswahl in permutations(kandidaten, k):
            kosten = sum(leerfahrt(pos[f], l, fahrzeit) for f, l in zip(fz_auswahl, lf_auswahl))
            if kosten < beste_kosten:
                beste, beste_kosten = list(zip(fz_auswahl, lf_auswahl)), kosten
    return beste


def vollstaendige_saetze(lieferung):
    """Werkstück-IDs, für die die Lieferung einen vollständigen Materialsatz trägt."""
    wert = lieferung.get("saetze", "")
    if isinstance(wert, str):
        wert = [x.strip() for x in wert.split(",") if x.strip()]
    saetze = set(wert or [])
    for w, teile in lieferung.get("satzinhalt", {}).items():
        soll = KOMPONENTEN_JE_SATZ[lieferung["ziel"]]
        if Counter(soll) - Counter(teile):
            saetze.discard(w)
    return saetze


def _naechster_bedarf(lieferung, produktionsbedarf):
    """Frühesten bekannten Materialbedarf ermitteln, den diese Lieferung decken kann."""
    saetze = vollstaendige_saetze(lieferung)
    passend = [
        b for b in produktionsbedarf
        if b.get("station") == lieferung.get("ziel")
        and b.get("werkstueck") in saetze
        and b.get("material_fehlend", True)
        and b.get("vorgaenger_fertig", True)
        and b.get("station_frei", True)
    ]
    if not passend:
        return None
    return min(passend, key=lambda b: (b["bedarf_ab"], b["werkstueck"]))


def regel_produktion(freie, offene, fahrzeit, jetzt, zustand=None):
    """Eigene Regel: Produktionswirkung vor Transportaufwand.

    Erwartete Zustandsfelder
    ------------------------
    produktionsbedarf:
        Liste bekannter Bedarfe mit mindestens
        werkstueck, station, bedarf_ab.
        Optional: material_fehlend, vorgaenger_fertig und station_frei (Default True).
    zulaessige_paarungen:
        Optionales Iterable aus (fahrzeug_id, lieferung_id). Fehlt es, gelten
        alle Kombinationen als zulässig.
    angekuendigte_lieferungen:
        Optional bekannte, noch nicht bereite Lieferungen. Damit darf ein
        Fahrzeug kurz für eine unmittelbar bevorstehende produktionskritische
        Lieferung zurückgehalten werden.
    rueckhalte_horizont:
        Maximaler Zeitraum in Sekunden bis zu einer angekündigten kritischen
        Lieferung; Default 30 s.
    aging_grenze:
        Nach dieser Wartezeit wird eine offene Lieferung nicht weiter
        zurückgestellt; Default 600 s.

    Zielhierarchie
    --------------
    1. Lange wartende Lieferungen gegen Verhungern absichern (Aging).
    2. Lieferung bevorzugen, die den zeitlich nächsten bekannten
       Produktionsbedarf deckt.
    3. Bei gleicher Produktionswirkung: geringste Leerfahrt.
    4. Danach deterministisch nach Lieferungs- und Fahrzeug-ID.

    Die Funktion gibt wie die anderen Planerregeln (fahrzeug_id, lieferungs_dict)
    zurück. Ein leeres Ergebnis kann bewusstes Zurückhalten bedeuten.
    """
    zustand = zustand or {}
    bedarf = zustand.get("produktionsbedarf", [])
    aging_grenze = zustand.get("aging_grenze", 600)
    rueckhalte_horizont = zustand.get("rueckhalte_horizont", 30)
    erlaubte = zustand.get("zulaessige_paarungen")
    erlaubte = set(map(tuple, erlaubte)) if erlaubte is not None else None

    freie_pos = dict(freie)
    offene = [lf for lf in offene if lf.get("bereit", jetzt) <= jetzt]
    if not freie_pos or not offene:
        return []

    def erlaubt(fz, lf):
        return erlaubte is None or (fz, lf["id"]) in erlaubte

    # Aging: sehr lange wartende Lieferungen dürfen nicht dauerhaft verdrängt werden.
    gealtert = [
        lf for lf in offene
        if jetzt - lf.get("bereit", jetzt) >= aging_grenze
    ]
    kandidaten = gealtert if gealtert else offene

    # Produktionswirkung jeder offenen Lieferung: frühester bekannte Bedarf.
    wirkung = {lf["id"]: _naechster_bedarf(lf, bedarf) for lf in kandidaten}

    # Bewusstes Zurückhalten ist nur erlaubt, wenn aktuell ausschließlich Vorrat
    # wartet und eine bekannte kritische Lieferung innerhalb des Horizonts bereit wird.
    if not gealtert and all(wirkung[lf["id"]] is None for lf in kandidaten):
        for kuenftig in zustand.get("angekuendigte_lieferungen", []):
            bereit_in = kuenftig.get("bereit", float("inf")) - jetzt
            if 0 < bereit_in <= rueckhalte_horizont and _naechster_bedarf(kuenftig, bedarf):
                return []

    zuordnung = []
    rest = list(kandidaten)

    while freie_pos and rest:
        beste = None
        for lf in rest:
            b = wirkung[lf["id"]]
            bedarf_ab = b["bedarf_ab"] if b is not None else float("inf")
            for fz, pos in freie_pos.items():
                if not erlaubt(fz, lf):
                    continue
                leer = leerfahrt(pos, lf, fahrzeit)
                ankunft = jetzt + leer + fahrzeit(lf["abholort"], lf["ziel"])
                verspaetung = max(0, ankunft - bedarf_ab) if b is not None else float("inf")
                schluessel = (
                    0 if lf in gealtert else 1,
                    0 if b is not None else 1,
                    bedarf_ab,
                    verspaetung,
                    leer,
                    lf["id"],
                    fz,
                )
                if beste is None or schluessel < beste[0]:
                    beste = (schluessel, fz, lf)

        if beste is None:
            break

        _, fz, lf = beste
        zuordnung.append((fz, lf))
        del freie_pos[fz]
        rest.remove(lf)

    return zuordnung


REGELN = {"fifo": regel_fifo, "gesamt": regel_gesamt, "produktion": regel_produktion}
