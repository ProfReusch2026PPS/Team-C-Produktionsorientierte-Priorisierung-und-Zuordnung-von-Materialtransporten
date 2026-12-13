"""Abschluss, Zeitgrenze und fehlender Fortschritt im Modell."""

import unittest
import simpy

from .laufende import laufbericht
from .planer import regel_fifo
from .simulation import Modell, simuliere


class Laufende(unittest.TestCase):
    def test_basisfall(self):
        for regel in ("fifo", "gesamt", "produktion"):
            with self.subTest(regel=regel):
                m = simuliere(regel, szenario="basisfall")
                self.assertIn("Vollständig abgeschlossen bei 1630 s", m.bericht)
                self.assertEqual(len(m.abgeschlossene_montagen), 18)
                self.assertEqual(set(m.bedarfstermine), m.abgeschlossene_montagen)

    def test_zeitgrenze_exklusiv(self):
        m = simuliere("fifo", max_zeit=123, szenario="basisfall")
        self.assertIn("Zeitgrenze erreicht", m.bericht)
        self.assertIn("Offene Lieferungen am Ende: 6", m.bericht)
        self.assertIn("L1: gebunden an R24", m.bericht)
        self.assertIn("L4: noch nicht bereit", m.bericht)
        self.assertTrue(all(e["zeit"] < 123 for e in m.log))

    def test_laufende_montage_und_rest(self):
        m = simuliere("fifo", max_zeit=250, szenario="basisfall")
        self.assertIn("P1.1 an RASS1: Montage läuft", m.bericht)
        self.assertIn("Restmaterial L1 an RASS1: {'800': 2, '814': 2}", m.bericht)

    def test_zeitweiser_entzug(self):
        m = simuliere("fifo", max_zeit=150, szenario="t7")
        self.assertIn("R24 entzogen", m.bericht)
        self.assertIn("L2: wartet auf Zuordnung", m.bericht)

    def test_fehlender_prozess_ohne_folgeereignis(self):
        bedarf = [{"werkstueck": "W1", "station": "RASS1", "bedarf_ab": 20}]
        m = Modell(simpy.Environment(), regel_fifo, {}, [], produktionsbedarf=bedarf)
        bericht = laufbericht(m, 1000)
        self.assertIn("Stillstand", bericht)
        self.assertIn("W1 an RASS1: Montage ausstehend", bericht)

    def test_wiederkehr_ohne_fortschritt(self):
        env = simpy.Environment()
        m = Modell(env, regel_fifo, {}, [])
        env.process(m.werkstueck_ankunft("W1", "RASS1", 10, 5, umlaufdauer=150))
        bericht = laufbericht(m, 350)
        self.assertIn("zwei Umläufe ohne Fortschritt", bericht)
        self.assertIn("W1 an RASS1: nach Weiterfahrt offen", bericht)
        self.assertIn("Zeitgrenze erreicht", bericht)

    def test_spaete_lieferung_nach_warnung(self):
        env = simpy.Environment()
        box = {"id": "L1", "bereit": 320, "abholort": "PICKSORT", "ziel": "RASS1",
               "saetze": "W1"}
        m = Modell(env, regel_fifo, {"R24": "PICKSORT"}, [box],
                   fahrzeit_fn=lambda a, b: 0 if a == b else 15, beladezeit=0, entladezeit=0)
        env.process(m.werkstueck_ankunft("W1", "RASS1", 10, 5, umlaufdauer=150))
        bericht = laufbericht(m, 500)
        self.assertIn("Warnung", bericht)
        self.assertIn("Vollständig abgeschlossen bei 465 s", bericht)

    def test_t6a_ist_ein_teilversuch(self):
        m = simuliere("fifo", szenario="t6a")
        self.assertIn("Teilversuch beendet", m.bericht)
        self.assertIn("nach Weiterfahrt offen", m.bericht)
