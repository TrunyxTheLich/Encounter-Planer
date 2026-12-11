def eintrag_waehlen(eintraege, bezeichnung, neu_erlaubt=False):
    nach_id = {eintrag[0]: eintrag for eintrag in eintraege}
    if not nach_id and not neu_erlaubt:
        raise ValueError(f"Keine Einträge vorhanden ({bezeichnung}).")
    for nummer, name, *_ in eintraege:
        print(f"  {nummer}  {name}")

    frage = f"{bezeichnung}-ID"
    if neu_erlaubt:
        frage += " (Enter für neuen Eintrag)"
    antwort = input(f"{frage}: ").strip()
    if neu_erlaubt and not antwort:
        return None
    ausgewaehlt = nach_id.get(int(antwort))
    if ausgewaehlt is None:
        raise ValueError(f"Unbekannte ID: {antwort}")
    return ausgewaehlt


def wert_eingeben(bezeichnung, bisher):
    return input(f"{bezeichnung} [{bisher}]: ").strip() or bisher
