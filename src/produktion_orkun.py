"""Kleine Prüffälle für Orkuns produktionsorientierte Zuordnungsregel.

Ausführen:
    python -m src.produktion_orkun
"""

from .planer import regel_produktion


def prueffall_zwei_wartende_lieferungen():
    """L_VORRAT ist älter, L_BEDARF soll wegen Produktionsbedarf zuerst fahren."""
    freie = [("R1", "PICKSORT")]
    offene = [
        {
            "id": "L_VORRAT", "bereit": 0, "abholort": "PICKSORT",
            "ziel": "RASS1", "saetze": "P2.1,P2.2",
        },
        {
            "id": "L_BEDARF", "bereit": 10, "abholort": "PICKSORT",
            "ziel": "RASS2", "saetze": "P1.1,P1.2",
        },
    ]

    zustand = {
        "produktionsbedarf": [
            {
                "werkstueck": "P1.1",
                "station": "RASS2",
                "bedarf_ab": 100,
                "material_fehlend": True,
                "vorgaenger_fertig": True,
            },
            {
                "werkstueck": "P2.1",
                "station": "RASS1",
                "bedarf_ab": 1000,
                "material_fehlend": True,
                "vorgaenger_fertig": True,
            },
        ],
    }

    def fahrzeit(von, nach):
        if von == nach:
            return 0
        return 20

    ergebnis = regel_produktion(freie, offene, fahrzeit, jetzt=20, zustand=zustand)
    ids = [(fz, lf["id"]) for fz, lf in ergebnis]
    erwartet = [("R1", "L_BEDARF")]
    assert ids == erwartet, (ids, erwartet)
    return ids


def prueffall_zurueckhalten():
    """Konkurrenzlogik: Vorrat wartet, kritische L3 wird in 15 s bereit -> Fahrzeug wartet."""
    freie = [("R25", "PICKSORT")]
    offene = [
        {
            "id": "L2", "bereit": 10, "abholort": "PICKSORT",
            "ziel": "RASS1", "saetze": "P2.1,P2.2,P2.3",
        },
    ]
    l3 = {
        "id": "L3", "bereit": 25, "abholort": "PICKSORT",
        "ziel": "RASS2", "saetze": "P1.1,P1.2,P1.3",
    }
    zustand = {
        "produktionsbedarf": [
            {
                "werkstueck": "P1.1", "station": "RASS2", "bedarf_ab": 300,
                "material_fehlend": True, "vorgaenger_fertig": True,
            },
        ],
        "angekuendigte_lieferungen": [l3],
        "rueckhalte_horizont": 30,
    }

    def fahrzeit(von, nach):
        return 0 if von == nach else 132

    ergebnis = regel_produktion(freie, offene, fahrzeit, jetzt=10, zustand=zustand)
    assert ergebnis == [], ergebnis
    return ergebnis


if __name__ == "__main__":
    print("Produktionspriorität:", prueffall_zwei_wartende_lieferungen())
    print("Zurückhalten bei t=10:", prueffall_zurueckhalten())
    print("Alle Prüffälle bestanden.")
