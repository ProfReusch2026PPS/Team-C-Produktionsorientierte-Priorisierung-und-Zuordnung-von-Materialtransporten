"""SimPy-Simulation der Materialtransporte mit Ereignisprotokoll.

Aktueller Umfang (Gerüst): Lieferbereitschaft -> Zuordnung -> Leerfahrt -> Beladen ->
Lastfahrt -> Entladen -> Material an Station. Fahrzeugpositionen werden fortgeschrieben.

Noch NICHT enthalten (TODO): Werkstückankünfte, Montage, Komponentenverbrauch,
Weiterfahrt bei Materialmangel, begrenzte Übergabeplätze, Fahrzeugentzug.

ALLE Zahlen in DEMO_* sind erfundene Platzhalter (Szenarioannahmen), keine MES-Werte.

Aufruf:  python -m src.simulation --regel fifo|gesamt|produktion
"""
from collections import deque
import argparse
import csv

import simpy

from .db import PROJEKT
from .laufende import laufbericht
from .planer import KOMPONENTEN_JE_SATZ, REGELN, regel_produktion, vollstaendige_saetze

# ---------- Demo-Eingangsdaten (Platzhalter!) ----------
DEMO_FAHRZEUGE = {"R1": "Lager", "R2": "Lager"}
DEMO_FAHRZEITEN = {  # Sekunden, symmetrisch; Platzhalter statt gemessener Fahrzeiten
    ("Lager", "S1"): 40, ("Lager", "S2"): 60, ("S1", "S2"): 30,
}
DEMO_LIEFERUNGEN = [
    {"id": "L1", "bereit": 0, "abholort": "Lager", "ziel": "S1"},
    {"id": "L2", "bereit": 5, "abholort": "Lager", "ziel": "S2"},
    {"id": "L3", "bereit": 10, "abholort": "Lager", "ziel": "S1"},
    {"id": "L4", "bereit": 50, "abholort": "Lager", "ziel": "S2"},
]
BELADEN, ENTLADEN = 10, 10  # Sekunden, Platzhalter
VORGAENGER = {"RASS2": "RASS1", "RASS3": "RASS2"}


def fahrzeit(a, b):
    if a == b:
        return 0
    return DEMO_FAHRZEITEN.get((a, b), DEMO_FAHRZEITEN.get((b, a)))


class Ereignisphase(simpy.Event):
    """Erst normale Ereignisse, dann Werkstückbesuche, zuletzt Neuplanung."""

    BESUCH = simpy.events.NORMAL + 1
    PLANUNG = BESUCH + 1

    def __init__(self, env, prioritaet):
        super().__init__(env)
        # Wie bei SimPys Timeout ist das Ereignis beim Einplanen erfolgreich.
        self._ok = True
        self._value = None
        env.schedule(self, priority=prioritaet)


class Modell:
    def __init__(self, env, regel, fahrzeuge, lieferungen, *,
                 fahrzeit_fn=fahrzeit, beladezeit=BELADEN, entladezeit=ENTLADEN,
                 platzkapazitaeten=None, produktionsbedarf=()):
        self.produktionsbedarf = list(produktionsbedarf)
        self.bedarfstermine = {
            (b["werkstueck"], b["station"]): b["bedarf_ab"]
            for b in self.produktionsbedarf
        }
        # A09 nutzt den ursprünglichen Termin, A11 die nächste bekannte Gelegenheit.
        self.naechster_bedarf = self.bedarfstermine.copy()
        self.besuche = {}
        self.fahrzeit = fahrzeit_fn
        self.beladezeit = beladezeit
        self.entladezeit = entladezeit
        self.env, self.regel = env, regel
        self.pos = dict(fahrzeuge)
        self.frei = set(fahrzeuge)
        self.entzugsdauern = {fz: deque() for fz in fahrzeuge}
        self.offene = []
        self.boxen_an_station = {}
        if platzkapazitaeten is None:
            platzkapazitaeten = dict.fromkeys(KOMPONENTEN_JE_SATZ, 2)
        self.uebergabeplaetze = {
            station: simpy.Resource(env, capacity=n)
            for station, n in platzkapazitaeten.items()
        }
        self.platzreservierungen = {}
        self.verbrauchte_saetze = set()
        self.abgeschlossene_montagen = set()
        self.log = []
        self.trigger = env.event()
        self.lieferungen = list(lieferungen)
        for lf in self.lieferungen:
            env.process(self.lieferung_bereit(lf))
        env.process(self.dispatcher())

    def protokoll(self, ereignis, identitaet, ressource="", zustand=""):
        self.log.append({"zeit": self.env.now, "ereignis": ereignis, "id": identitaet,
                         "ressource": ressource, "zustand": zustand})

    def anstossen(self):
        if not self.trigger.triggered:
            self.trigger.succeed()

    def lieferung_bereit(self, lf):
        yield self.env.timeout(lf["bereit"])
        self.offene.append(lf)
        zustand = f"ziel={lf['ziel']}"
        if lf.get("saetze"):
            zustand += f" saetze={lf['saetze']}"
        for werkstueck, teile in lf.get("satzinhalt", {}).items():
            zustand += f" inhalt.{werkstueck}={','.join(teile)}"
        self.protokoll("lieferbereit", lf["id"], zustand=zustand)
        self.anstossen()

    def dispatcher(self):
        while True:
            yield self.trigger
            # Bis zum Ende der Besuchsphase teilen sich alle Auslöser diesen Trigger.
            yield Ereignisphase(self.env, Ereignisphase.PLANUNG)
            self.trigger = self.env.event()
            freie = [(f, self.pos[f]) for f in sorted(self.frei)]
            if not freie or not self.offene:
                continue
            argumente = (freie, list(self.offene), self.fahrzeit, self.env.now)
            if self.regel is regel_produktion:
                zuordnungen = self.regel(*argumente, zustand=self.planungszustand())
            else:
                zuordnungen = self.regel(*argumente)
            for fz, lf in zuordnungen:
                self.frei.discard(fz)
                self.offene.remove(lf)
                self.protokoll("zuordnung", lf["id"], fz)
                self.env.process(self.transport(fz, lf))

    def station_belegt(self, station):
        laufend = self.verbrauchte_saetze - self.abgeschlossene_montagen
        return any(st == station for _, st in laufend)

    def planungszustand(self):
        bedarf = []
        for eintrag in self.produktionsbedarf:
            w, st = eintrag["werkstueck"], eintrag["station"]
            if (w, st) in self.verbrauchte_saetze:
                continue
            vorgaenger = VORGAENGER.get(st)
            bedarf.append({
                **eintrag,
                "bedarf_ab": self.naechster_bedarf[w, st],
                "material_fehlend": self.finde_materialbox(w, st) is None,
                "vorgaenger_fertig": vorgaenger is None or (w, vorgaenger) in self.abgeschlossene_montagen,
                "station_frei": not self.station_belegt(st),
            })
        return {"produktionsbedarf": bedarf}

    def finde_materialbox(self, werkstueck, station):
        if (werkstueck, station) in self.verbrauchte_saetze:
            return None

        for box_id, box in self.boxen_an_station.items():
            if box["ziel"] != station:
                continue

            if werkstueck in vollstaendige_saetze(box):
                return box_id

        return None

    def verbrauche_materialsatz(self, werkstueck, station):
        box_id = self.finde_materialbox(werkstueck, station)
        if box_id is not None:
            self.verbrauchte_saetze.add((werkstueck, station))
        return box_id

    def werkstueck_durchlauf(self, werkstueck, route):
        ankunft = route["RASS1"]["bedarf_ab"]
        for station in ("RASS1", "RASS2", "RASS3"):
            yield from self.werkstueck_ankunft(
                werkstueck, station, ankunft, route[station]["montage_dauer"], umlaufdauer=150,
            )
            # W1: zwei Bandabschnitte über Messen bzw. Kamera, je 15 s angenommen.
            ankunft = self.env.now + 2 * 15

    def besuch_anmelden(self, station, termin, werkstueck):
        # A09: Alle Ankünfte dieser Station bis nach den normalen Ereignissen sammeln.
        if station not in self.besuche:
            self.besuche[station] = []
            sammelende = Ereignisphase(self.env, Ereignisphase.BESUCH)
            sammelende.callbacks.append(lambda event: self.besuche_freigeben(station))

        freigabe = self.env.event()
        self.besuche[station].append((termin, werkstueck, freigabe))
        return freigabe

    def besuche_freigeben(self, station):
        besuche = self.besuche.pop(station)
        # Erst die Prüfung des einzelnen Besuchs belegt den Platz für die Montage.
        for _, _, freigabe in sorted(besuche, key=lambda besuch: besuch[:2]):
            freigabe.succeed()

    def werkstueck_ankunft(self, werkstueck, station, ankunftszeit, montage_dauer,
                           *, umlaufdauer=None):
        # Ohne Bedarfsliste gilt die erste Ankunft auch bei jeder Wiederkehr.
        termin = self.bedarfstermine.get((werkstueck, station), ankunftszeit)
        yield self.env.timeout(ankunftszeit - self.env.now)

        while True:
            yield self.besuch_anmelden(station, termin, werkstueck)
            self.protokoll("werkstueck_ankunft", werkstueck, station)
            vorgaenger = VORGAENGER.get(station)
            if vorgaenger and (werkstueck, vorgaenger) not in self.abgeschlossene_montagen:
                grund = "vorgaenger"
            elif self.station_belegt(station):
                grund = "station_belegt"
            else:
                box_id = self.verbrauche_materialsatz(werkstueck, station)
                if box_id is not None:
                    break
                grund = "material"

            self.protokoll("bearbeitung_verpasst", werkstueck, station,
                           zustand=f"grund={grund}")
            self.protokoll("weiterfahrt", werkstueck, station)

            if umlaufdauer is not None:
                self.naechster_bedarf[werkstueck, station] = self.env.now + umlaufdauer
            self.anstossen()
            if umlaufdauer is None:
                return
            yield self.env.timeout(umlaufdauer)

        self.protokoll("montage_start", werkstueck, station, zustand=f"box={box_id}")
        for pno in KOMPONENTEN_JE_SATZ[station]:
            self.protokoll(
                "komponente_verbraucht", werkstueck, station,
                zustand=f"box={box_id} pno={pno}",
            )

        self.anstossen()
        yield self.env.timeout(montage_dauer)
        self.abgeschlossene_montagen.add((werkstueck, station))
        self.protokoll("montage_ende", werkstueck, station)
        self.leere_box_freigeben(box_id)
        self.anstossen()

    def leere_box_freigeben(self, box_id):
        box = self.boxen_an_station[box_id]
        station = box["ziel"]
        if not all((w, station) in self.abgeschlossene_montagen for w in box["saetze"].split(",")):
            return
        platz = self.platzreservierungen.pop(box_id, None)
        del self.boxen_an_station[box_id]
        self.protokoll("box_entnommen", box_id, zustand=f"station={station}")
        if platz is not None:
            self.uebergabeplaetze[station].release(platz)

    def entzug_anfordern(self, fz, zeitpunkt, dauer):
        if dauer <= 0:
            raise ValueError("Die Entzugsdauer muss positiv sein")
        yield self.env.timeout(zeitpunkt - self.env.now)
        self.entzugsdauern[fz].append(dauer)
        self.protokoll("entzug_angefordert", fz, fz, zustand=f"dauer={dauer}")
        if fz in self.frei:
            self.frei.remove(fz)
            self.anstossen()
            yield from self.entzug_ausfuehren(fz)

    def entzug_ausfuehren(self, fz):
        while self.entzugsdauern[fz]:
            dauer = self.entzugsdauern[fz].popleft()
            self.protokoll("fahrzeug_entzogen", fz, fz, zustand=f"dauer={dauer}")
            yield self.env.timeout(dauer)
            self.protokoll("fahrzeug_zurueck", fz, fz, zustand=f"pos={self.pos[fz]}")
        self.frei.add(fz)
        self.anstossen()

    def transport(self, fz, lf):
        yield self.env.timeout(self.fahrzeit(self.pos[fz], lf["abholort"]))
        self.pos[fz] = lf["abholort"]
        self.protokoll("ankunft_abholort", lf["id"], fz, zustand=f"pos={self.pos[fz]}")

        yield self.env.timeout(self.beladezeit)
        self.protokoll("beladen", lf["id"], fz)

        yield self.env.timeout(self.fahrzeit(lf["abholort"], lf["ziel"]))
        self.pos[fz] = lf["ziel"]
        self.protokoll("ankunft_ziel", lf["id"], fz, zustand=f"pos={self.pos[fz]}")

        plaetze = self.uebergabeplaetze.get(lf["ziel"])
        if plaetze is not None:
            ankunft = self.env.now
            platz = plaetze.request()
            yield platz
            self.platzreservierungen[lf["id"]] = platz
            if self.env.now > ankunft:
                self.protokoll("transportwartezeit", lf["id"], fz,
                               zustand=f"station={lf['ziel']} dauer={self.env.now - ankunft}")

        yield self.env.timeout(self.entladezeit)
        self.boxen_an_station[lf["id"]] = lf
        self.protokoll("material_an_station", lf["id"], fz, zustand=f"station={lf['ziel']}")

        self.protokoll("fahrzeug_frei", fz, fz, zustand=f"pos={self.pos[fz]}")
        self.anstossen()
        if self.entzugsdauern[fz]:
            yield from self.entzug_ausfuehren(fz)
        else:
            self.frei.add(fz)

VERSUCHSFAELLE = ("basisfall", "stressfall_1", "stressfall_2")


def simuliere(regelname, max_zeit=10_000, szenario="demo", *, fahrzeitstufe=None):
    env = simpy.Environment()
    regel = REGELN[regelname]

    if fahrzeitstufe is not None and szenario not in VERSUCHSFAELLE:
        raise ValueError("Fahrzeitstufen sind nur für die drei M5-Versuche vorgesehen")

    if szenario in VERSUCHSFAELLE:
        from .testdatensatz import lade_testdatensatz

        ordner = PROJEKT / "data" / "testdaten" / szenario
        fahrzeuge, fahrzeit_fn, lieferungen, bedarf = lade_testdatensatz(ordner)
        if fahrzeitstufe is not None:
            from .sensitivitaet import fahrzeit_fn as lade_fahrzeit
            fahrzeit_fn = lade_fahrzeit(f"AP-fahrzeit-{fahrzeitstufe}")
        m = Modell(env, regel, fahrzeuge, lieferungen, produktionsbedarf=bedarf,
                   fahrzeit_fn=fahrzeit_fn, beladezeit=0, entladezeit=0)
        if szenario == "stressfall_2":
            with (ordner / "fahrzeugentzug.csv").open(encoding="utf-8-sig", newline="") as datei:
                entzug, = csv.DictReader(datei, delimiter=";")
            env.process(m.entzug_anfordern(
                entzug["fahrzeug"], zeitpunkt=int(entzug["anforderung_s"]),
                dauer=int(entzug["dauer_s"]),
            ))
        routen = {}
        for b in bedarf:
            routen.setdefault(b["werkstueck"], {})[b["station"]] = b
        for werkstueck, route in routen.items():
            env.process(m.werkstueck_durchlauf(werkstueck, route))
    elif szenario == "konkurrenz":
        from .testdatensatz import KONKURRENZ, lade_testdatensatz

        fahrzeuge, fahrzeit_fn, lieferungen, bedarf = lade_testdatensatz(KONKURRENZ)
        m = Modell(
            env, regel, fahrzeuge, lieferungen, produktionsbedarf=bedarf,
            fahrzeit_fn=fahrzeit_fn, beladezeit=0, entladezeit=0,
        )
    elif szenario == "regelvergleich":
        # Identische Fahrzeiten, identischer Bedarf. Nur L2 hat den vollständigen Satz.
        box = {"bereit": 0, "abholort": "PICKSORT", "ziel": "RASS1", "saetze": "W1"}
        boxen = [dict(box, id="L1", satzinhalt={"W1": ["800"]}), dict(box, id="L2")]
        bedarf = [{"werkstueck": "W1", "station": "RASS1", "bedarf_ab": 20}]
        m = Modell(env, regel, {"R24": "PICKSORT"}, boxen, produktionsbedarf=bedarf,
                   fahrzeit_fn=lambda start, ziel: 0 if start == ziel else 15,
                   beladezeit=0, entladezeit=0)
        env.process(m.werkstueck_ankunft("W1", "RASS1", 20, 136, umlaufdauer=150))
    elif szenario == "t6a":
        # Negativtest bis zur ersten Weiterfahrt: 814 fehlt im reservierten Satz.
        box = {"id": "L1", "bereit": 0, "abholort": "PICKSORT", "ziel": "RASS1",
               "saetze": "P1.1", "satzinhalt": {"P1.1": ["800"]}}
        m = Modell(env, regel, {"R24": "PICKSORT"}, [box],
                   fahrzeit_fn=lambda start, ziel: 0 if start == ziel else 15,
                   beladezeit=0, entladezeit=0)
        env.process(m.werkstueck_ankunft("P1.1", "RASS1", 20, 136))
    elif szenario == "t6b":
        # Vollstaendige Saetze an beiden Stationen; beim ersten RASS2-Besuch fehlt der Vorgaenger.
        boxen = [
            {"id": "L1", "bereit": 0, "abholort": "PICKSORT", "ziel": "RASS1", "saetze": "W1"},
            {"id": "L2", "bereit": 0, "abholort": "PICKSORT", "ziel": "RASS2", "saetze": "W1"},
        ]
        m = Modell(
            env, regel, {"R24": "PICKSORT", "R25": "PICKSORT"}, boxen,
            fahrzeit_fn=lambda start, ziel: 0 if start == ziel else 10,
            beladezeit=0, entladezeit=0,
        )
        env.process(m.werkstueck_ankunft("W1", "RASS2", 30, 121, umlaufdauer=150))
        env.process(m.werkstueck_ankunft("W1", "RASS1", 40, 136))
    elif szenario == "t5":
        # Kontrollierter Kapazitaetstest mit festen Testzeiten in Sekunden.
        boxen = [
            {"id": f"L{i}", "bereit": 0, "abholort": "PICKSORT", "ziel": "RASS1",
             "saetze": f"W{i}"}
            for i in range(1, 4)
        ]
        m = Modell(
            env, regel, {"R24": "PICKSORT"}, boxen,
            fahrzeit_fn=lambda start, ziel: 0 if start == ziel else 10,
            beladezeit=0, entladezeit=0,
        )
        env.process(m.werkstueck_ankunft("W1", "RASS1", 52, 5))

    elif szenario in ("t4", "t7"):
        from .testdatensatz import KONKURRENZ, lade_testdatensatz

        fahrzeuge, fahrzeit_fn, lieferungen, _ = lade_testdatensatz(KONKURRENZ)
        # T4/T7: Zwei Lieferungen sind ab 0 s bereit, nur R24 ist verfuegbar.
        boxen = [dict(lf, bereit=0) for lf in lieferungen if lf["id"] in ("L1", "L2")]
        m = Modell(
            env, regel, {"R24": fahrzeuge["R24"]}, boxen,
            fahrzeit_fn=fahrzeit_fn, beladezeit=0, entladezeit=0,
        )
        if szenario == "t7":
            # Testvorgabe: Anforderung bei 50 s; Sperre ab Freigabe fuer 60 s.
            env.process(m.entzug_anfordern("R24", zeitpunkt=50, dauer=60))
    elif szenario == "demo":
        m = Modell(env, regel, DEMO_FAHRZEUGE, DEMO_LIEFERUNGEN)
    elif szenario in ("t1", "t2", "t3"):
        from .testdatensatz import KONKURRENZ, lade_testdatensatz

        _, _, lieferungen, bedarf = lade_testdatensatz(KONKURRENZ)
        box = next(lf for lf in lieferungen if lf["id"] == "L1")
        auftrag = next(
            zeile for zeile in bedarf
            if zeile["werkstueck"] == "P1.1" and zeile["station"] == "RASS1"
        )

        lastfahrzeit = {"t1": 15, "t2": 25, "t3": 20}[szenario]
        m = Modell(
            env, regel, {"R24": box["abholort"]}, [box],
            fahrzeit_fn=lambda start, ziel: 0 if start == ziel else lastfahrzeit,
            beladezeit=0, entladezeit=0,
        )
        env.process(m.werkstueck_ankunft(
            "P1.1", "RASS1", 20, int(auftrag["montage_dauer"]),
            umlaufdauer=20 if szenario == "t2" else None,
        ))
    else:
        raise ValueError(f"Unbekanntes Szenario: {szenario}")

    m.bericht = laufbericht(m, max_zeit, vollstaendiger_lauf=szenario in VERSUCHSFAELLE)
    return m


def schreibe_protokoll(ziel, log):
    with open(ziel, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["zeit", "ereignis", "id", "ressource", "zustand"], delimiter=";")
        w.writeheader()
        w.writerows(log)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--regel", choices=REGELN, default="fifo")
    p.add_argument("--szenario", choices=["demo", *VERSUCHSFAELLE, "konkurrenz", "regelvergleich", "t1", "t2", "t3", "t4", "t5", "t6a", "t6b", "t7"], default="demo")
    args = p.parse_args()

    m = simuliere(args.regel, szenario=args.szenario)

    dateiname = f"ereignisprotokoll_{args.regel}.csv"
    if args.szenario != "demo":
        dateiname = f"ereignisprotokoll_{args.regel}_{args.szenario}.csv"
    ziel = PROJEKT / "ergebnisse" / dateiname
    schreibe_protokoll(ziel, m.log)
    for e in m.log:
        print(f"{e['zeit']:>6} s  {e['ereignis']:20s} {e['id']:4s} {e['ressource']:3s} {e['zustand']}")
    print(f"\nProtokoll: {ziel}")
    print(m.bericht)


if __name__ == "__main__":
    main()