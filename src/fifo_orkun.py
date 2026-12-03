"""FIFO-Übergabeschnittstelle für Arbeitspaket B (Orkun Yavas).

Diese Datei ergänzt die bestehende Simulationsschnittstelle in src.planer um eine
einfache ID-Rückgabe für die Anbindung und den R1/R2-Kleinstfall aus dem Aufgabenblatt.

Die eigentliche Simulation verwendet weiterhin regel_fifo aus src.planer und erhält
dort die vollständigen Lieferungs-Dicts. fifo_zuordnung_ids liefert dagegen genau
die für die Übergabe vereinbarte Form:
    [("R1", "L1"), ("R2", "L2")]
"""

from .planer import regel_fifo


def fifo_zuordnung_ids(freie, offene, fahrzeit, jetzt, zustand=None):
    """FIFO-Zuordnung mit Rückgabe ausschließlich als (Fahrzeug-ID, Lieferungs-ID).

    Eingaben entsprechen der vorhandenen planer.py-Schnittstelle:

    freie:
        Liste von (fahrzeug_id, position), z. B. [("R1", "P1"), ("R2", "P2")].

    offene:
        Liste der zum Entscheidungszeitpunkt bekannten Lieferungs-Dicts.
        Verwendete Feldnamen:
          - id: Lieferungs-ID
          - bereit: Bereitstellungszeit in Sekunden
          - abholort: Abholort
        Weitere Felder (z. B. auftrag, ziel, positionen, zweck, quelle) dürfen
        vorhanden sein und bleiben unverändert.

    fahrzeit:
        Funktion fahrzeit(von, nach) -> Fahrtdauer in Sekunden.

    jetzt:
        Aktuelle Simulationszeit. Es werden nur Lieferungen mit bereit <= jetzt
        an die FIFO-Regel übergeben.

    zustand:
        Optionaler zusätzlicher Zustand; für FIFO nicht benötigt.

    Gleichstände:
      1. Gleiche Bereitstellungszeit -> kleinere Lieferungs-ID zuerst.
      2. Gleiche Leerfahrtdauer -> kleinere Fahrzeug-ID zuerst.

    Rückgabe:
        Liste von (fahrzeug_id, lieferung_id).
    """
    bereitstehend = [lf for lf in offene if lf["bereit"] <= jetzt]
    zuordnung = regel_fifo(freie, bereitstehend, fahrzeit, jetzt, zustand)
    return [(fahrzeug_id, lieferung["id"]) for fahrzeug_id, lieferung in zuordnung]


def r1_r2_testfall():
    """R1/R2-Kleinstfall aus Arbeitspaket B; erwartete FIFO-Gesamtdauer: 12 s."""
    freie = [
        ("R1", "POS_R1"),
        ("R2", "POS_R2"),
    ]
    offene = [
        {"id": "L1", "bereit": 0, "abholort": "ABHOL_L1", "ziel": "RASS1"},
        {"id": "L2", "bereit": 1, "abholort": "ABHOL_L2", "ziel": "RASS2"},
    ]

    fahrzeiten = {
        ("POS_R1", "ABHOL_L1"): 2,
        ("POS_R1", "ABHOL_L2"): 3,
        ("POS_R2", "ABHOL_L1"): 4,
        ("POS_R2", "ABHOL_L2"): 10,
    }

    def fahrzeit(von, nach):
        return fahrzeiten[(von, nach)]

    return fifo_zuordnung_ids(
        freie=freie,
        offene=offene,
        fahrzeit=fahrzeit,
        jetzt=1,
    )


if __name__ == "__main__":
    erwartet = [("R1", "L1"), ("R2", "L2")]
    ergebnis = r1_r2_testfall()
    print("FIFO R1/R2:", ergebnis)
    assert ergebnis == erwartet
    print("Test bestanden.")
