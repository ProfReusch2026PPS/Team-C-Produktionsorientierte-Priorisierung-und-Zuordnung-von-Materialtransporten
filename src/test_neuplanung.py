"""A11: Entscheidungszeitpunkt, Wiederkehr und Bindung bei Neuplanung."""

import unittest

import simpy

from .planer import regel_produktion
from .simulation import Modell


def lieferung(nummer, bereit=0):
    return {"id": f"L{nummer}", "bereit": bereit, "abholort": "PICKSORT",
            "ziel": "RASS1", "saetze": f"W{nummer}"}


class Neuplanung(unittest.TestCase):
    def test_reine_bedarfswechsel(self):
        env = simpy.Environment()
        aufrufe = []

        def abwarten(freie, offene, fahrzeit, jetzt):
            aufrufe.append((jetzt, modell.station_belegt("RASS1")))
            return []

        modell = Modell(env, abwarten, {"R24": "PICKSORT"}, [lieferung(2)])
        modell.boxen_an_station["L1"] = lieferung(1)
        env.process(modell.werkstueck_ankunft("W1", "RASS1", 20, 10))
        env.run(until=31)
        self.assertEqual(aufrufe, [(0, False), (20, True), (30, False)])

    def test_wiederkehr_und_gleichzeitige_lieferungen(self):
        for reihenfolge in ((1, 2), (2, 1)):
            with self.subTest(reihenfolge=reihenfolge):
                env = simpy.Environment()
                bedarf = [{"werkstueck": "W1", "station": "RASS1", "bedarf_ab": 20},
                          {"werkstueck": "W2", "station": "RASS1", "bedarf_ab": 50}]
                boxen = [lieferung(n, 20) for n in reihenfolge]
                modell = Modell(env, regel_produktion, {"R24": "PICKSORT"}, boxen,
                                produktionsbedarf=bedarf, fahrzeit_fn=lambda a, b: 0 if a == b else 10,
                                beladezeit=0, entladezeit=0)
                env.process(modell.werkstueck_ankunft("W1", "RASS1", 20, 10, umlaufdauer=150))
                env.run(until=21)
                self.assertEqual(modell.bedarfstermine["W1", "RASS1"], 20)
                self.assertEqual(modell.naechster_bedarf["W1", "RASS1"], 170)
                self.assertEqual([e["id"] for e in modell.log if e["ereignis"] == "zuordnung"], ["L2"])
                env.run(until=181)
                self.assertIn(("W1", "RASS1"), modell.abgeschlossene_montagen)

    def test_weiterfahrt_ohne_fahrzeugereignis(self):
        env = simpy.Environment()
        aufrufe = []

        def abwarten(freie, offene, fahrzeit, jetzt):
            aufrufe.append(jetzt)
            return []

        modell = Modell(env, abwarten, {"R24": "PICKSORT"}, [lieferung(1)])
        for w in ("W1", "W2"):
            env.process(modell.werkstueck_ankunft(w, "RASS1", 20, 10, umlaufdauer=150))
        env.run(until=171)
        self.assertEqual(aufrufe, [0, 20, 170])
        self.assertEqual(modell.naechster_bedarf["W1", "RASS1"], 320)

    def test_materialzugang_bei_entzug(self):
        env = simpy.Environment()
        aufrufe = []

        def regel(freie, offene, fahrzeit, jetzt):
            aufrufe.append((jetzt, [fz for fz, _ in freie], [lf["id"] for lf in offene]))
            if jetzt == 0:
                return [("R24", offene[0])]
            return []

        modell = Modell(env, regel, {"R24": "PICKSORT", "R25": "PICKSORT"},
                        [lieferung(1), lieferung(2)], beladezeit=0, entladezeit=0,
                        fahrzeit_fn=lambda a, b: 0 if a == b else 10)
        env.process(modell.entzug_anfordern("R24", 5, 30))
        env.run(until=41)
        self.assertEqual(aufrufe, [(0, ["R24", "R25"], ["L1", "L2"]),
                                   (10, ["R25"], ["L2"]), (40, ["R24", "R25"], ["L2"])])
