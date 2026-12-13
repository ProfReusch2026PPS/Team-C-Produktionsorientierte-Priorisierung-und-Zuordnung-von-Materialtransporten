"""A09: Montagepriorität bei gleichzeitigen Werkstückbesuchen."""

import unittest

import simpy

from .planer import REGELN
from .pruefung import pruefe
from .simulation import Modell


class Montageprioritaet(unittest.TestCase):
    def lauf(self, reihenfolge, termine, ankunft, unvollstaendig=False):
        env = simpy.Environment()
        box = {"id": "L1", "bereit": 0, "abholort": "PICKSORT",
               "ziel": "RASS1", "saetze": "W1,W2"}
        if unvollstaendig:
            box["satzinhalt"] = {"W2": ["800"]}
        bedarf = [{"werkstueck": w, "station": "RASS1", "bedarf_ab": t}
                  for w, t in termine.items()]
        modell = Modell(env, REGELN["fifo"], {"R24": "PICKSORT"}, [box],
                        fahrzeit_fn=lambda a, b: 0 if a == b else 20,
                        beladezeit=0, entladezeit=0, produktionsbedarf=bedarf)
        for w in reihenfolge:
            env.process(modell.werkstueck_ankunft(w, "RASS1", ankunft[w], 10,
                                                 umlaufdauer=150))
        env.run(until=350)
        self.assertEqual(pruefe(modell.log), [])
        return modell.log

    def vergleich(self, termine, ankunft, erwartet, unvollstaendig=False):
        log = self.lauf(["W1", "W2"], termine, ankunft, unvollstaendig)
        self.assertEqual(log, self.lauf(["W2", "W1"], termine, ankunft, unvollstaendig))
        starts = [(e["zeit"], e["id"]) for e in log if e["ereignis"] == "montage_start"]
        self.assertEqual(starts, erwartet)
        return log

    def test_frueherer_bedarf_vor_id(self):
        log = self.vergleich({"W1": 20, "W2": 10}, {"W1": 20, "W2": 20},
                             [(20, "W2"), (170, "W1")])
        gruende = [(e["id"], e["zustand"]) for e in log if e["ereignis"] == "bearbeitung_verpasst"]
        self.assertEqual(gruende, [("W1", "grund=station_belegt")])

    def test_gleicher_bedarf_kleinere_id(self):
        self.vergleich({"W1": 20, "W2": 20}, {"W1": 20, "W2": 20},
                       [(20, "W1"), (170, "W2")])

    def test_wiederkehr_behaelt_ersten_termin(self):
        self.vergleich({}, {"W1": 160, "W2": 10}, [(160, "W2"), (310, "W1")])

    def test_unvollstaendiger_satz_blockiert_niemanden(self):
        log = self.vergleich({"W1": 20, "W2": 10}, {"W1": 20, "W2": 20},
                             [(20, "W1")], unvollstaendig=True)
        self.assertFalse(any(e["id"] == "W2" and e["ereignis"] == "komponente_verbraucht"
                             for e in log))
