"""A13: Lauf bis zum letzten Ereignis oder zur exklusiven Zeitgrenze."""

from collections import Counter

from .planer import KOMPONENTEN_JE_SATZ


def restbestand(modell):
    for box_id, box in modell.boxen_an_station.items():
        station = box["ziel"]
        teile = Counter()
        for w in filter(None, box.get("saetze", "").split(",")):
            if (w, station) not in modell.verbrauchte_saetze:
                teile.update(box.get("satzinhalt", {}).get(w, KOMPONENTEN_JE_SATZ[station]))
        if teile:
            yield f"Restmaterial {box_id} an {station}: {dict(teile)}"


def laufbericht(modell, max_zeit, *, vollstaendiger_lauf=True):
    env = modell.env
    if max_zeit <= env.now:
        raise ValueError("Die Zeitgrenze muss in der Zukunft liegen")
    while env.peek() < max_zeit:
        env.step()
    zeitlimit = env.peek() != float("inf")
    if zeitlimit:
        env.run(until=max_zeit)

    lieferungen = {lf["id"]: "noch nicht bereit" for lf in modell.lieferungen}
    offen = set(modell.bedarfstermine) if vollstaendiger_lauf else set()
    entzogen = set()
    wiederkehr = set()
    fehlversuche = Counter()
    warnungen = set()
    letzte_montage = None
    for e in modell.log:
        art, ident, res = e["ereignis"], e["id"], e["ressource"]
        paar = (ident, res)
        if art == "lieferbereit":
            lieferungen[ident] = "wartet auf Zuordnung"
        elif art == "zuordnung":
            lieferungen[ident] = f"gebunden an {res}"
        elif art == "ankunft_ziel":
            lieferungen[ident] = f"am Ziel, Übergabe ausstehend mit {res}"
        elif art == "material_an_station":
            lieferungen.pop(ident)
        elif art == "fahrzeug_entzogen":
            entzogen.add(res)
        elif art == "fahrzeug_zurueck":
            entzogen.discard(res)
        elif art == "werkstueck_ankunft":
            wiederkehr.discard(paar)
        elif art == "weiterfahrt":
            wiederkehr.add(paar)
            fehlversuche[paar] += 1
            if fehlversuche[paar] == 3:
                warnungen.add(f"{ident} an {res} bei {e['zeit']} s")
        elif art == "montage_ende":
            letzte_montage = e["zeit"]
            offen.discard(paar)
        if art in {"material_an_station", "montage_start", "montage_ende"}:
            fehlversuche.clear()

    laufend = modell.verbrauchte_saetze - modell.abgeschlossene_montagen
    details = [f"Lieferung {lf}: {zustand}" for lf, zustand in lieferungen.items()]
    for w, st in sorted(offen | laufend | wiederkehr):
        if (w, st) in laufend:
            zustand = "Montage läuft"
        elif (w, st) in wiederkehr:
            zustand = "nach Weiterfahrt offen"
        else:
            zustand = "Montage ausstehend"
        details.append(f"{w} an {st}: {zustand}")
    details.extend(f"{fz} entzogen" for fz in sorted(entzogen))
    for fz, dauern in modell.entzugsdauern.items():
        if dauern:
            details.append(f"{fz}: {len(dauern)} Entzug/Entzüge angefordert")

    if zeitlimit:
        status = "Zeitgrenze erreicht"
    elif not vollstaendiger_lauf:
        status = "Teilversuch beendet"
    elif details:
        status = "Stillstand: offene Arbeit ohne Folgeereignis"
    else:
        status = "Vollständig abgeschlossen"

    zeilen = [f"Laufstatus: {status} bei {env.now} s",
              f"Offene Lieferungen am Ende: {len(lieferungen)}",
              f"Abgeschlossene Montagen: {len(modell.abgeschlossene_montagen)}"]
    if letzte_montage is not None:
        zeilen.append(f"Letztes Montageende: {letzte_montage} s")
    zeilen.extend(details)
    zeilen.extend(restbestand(modell))
    for hinweis in sorted(warnungen):
        zeilen.append(f"Warnung: zwei Umläufe ohne Fortschritt, {hinweis}")
    return "\n".join(zeilen)
