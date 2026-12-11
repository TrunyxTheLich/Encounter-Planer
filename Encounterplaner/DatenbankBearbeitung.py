import sqlite3

from DatenbankBefehle import Begegnungsdatenbank
from KonsolenEingabe import eintrag_waehlen, wert_eingeben


def monster_verwalten(datenbank):
    monster = eintrag_waehlen(datenbank.monster_auflisten(), "Monster", neu_erlaubt=True)
    if monster is None:
        name = input("Name: ")
        trefferpunkte = int(input("Trefferpunkte: "))
        ruestungsklasse = int(input("Rüstungsklasse: "))
        datenbank.monster_anlegen(name, trefferpunkte, ruestungsklasse)
    else:
        monster_id, name, trefferpunkte, ruestungsklasse = monster
        datenbank.monster_bearbeiten(
            monster_id,
            wert_eingeben("Name", name),
            int(wert_eingeben("Trefferpunkte", trefferpunkte)),
            int(wert_eingeben("Rüstungsklasse", ruestungsklasse)),
        )
    print("Monster gespeichert.")


def monster_anzeigen(datenbank):
    monsterliste = datenbank.monster_auflisten()
    if not monsterliste:
        print("Noch keine Monster vorhanden.")
        return

    print("\nMonster")
    for monster_id, name, trefferpunkte, ruestungsklasse in monsterliste:
        print(f"  {monster_id}  {name} | {trefferpunkte} TP | RK {ruestungsklasse}")


def monster_loeschen(datenbank):
    monster_id, name, *_ = eintrag_waehlen(datenbank.monster_auflisten(), "Monster")
    print("Dabei werden auch alle Zuordnungen dieses Monsters zu Begegnungen entfernt.")
    if input(f"Monster {name} (ID {monster_id}) löschen? [ja/Nein]: ").strip().lower() == "ja":
        datenbank.monster_loeschen(monster_id)
        print("Monster gelöscht.")
    else:
        print("Löschen abgebrochen.")


def begegnung_verwalten(datenbank):
    begegnung = eintrag_waehlen(
        datenbank.begegnungen_auflisten(), "Begegnung", neu_erlaubt=True
    )
    if begegnung is None:
        datenbank.begegnung_anlegen(input("Name: "), input("Notizen: "))
    else:
        begegnungs_id, name, notizen = begegnung
        name = wert_eingeben("Name", name)
        neue_notizen = input(f"Notizen [{notizen}] (Enter zum Behalten, - zum Leeren): ")
        if neue_notizen == "-":
            neue_notizen = ""
        elif not neue_notizen:
            neue_notizen = notizen
        datenbank.begegnung_bearbeiten(begegnungs_id, name, neue_notizen)
    print("Begegnung gespeichert.")


def monsteranzahl_bearbeiten(datenbank):
    begegnungs_id, name, _ = eintrag_waehlen(datenbank.begegnungen_auflisten(), "Begegnung")
    print(f"Monster in {name}:")
    for _, monstername, _, _, anzahl in datenbank.begegnungsmonster_auflisten(begegnungs_id):
        print(f"  {anzahl} x {monstername}")

    monster_id, *_ = eintrag_waehlen(datenbank.monster_auflisten(), "Monster")
    anzahl = int(input("Gesamtanzahl: "))
    datenbank.monsteranzahl_setzen(begegnungs_id, monster_id, anzahl)
    print("Monsteranzahl gespeichert.")


def begegnungen_anzeigen(datenbank):
    begegnungen = datenbank.begegnungsuebersicht_laden()
    if not begegnungen:
        print("Noch keine Begegnungen vorhanden.")
        return

    for begegnung in begegnungen:
        print(f"\n{begegnung['id']}  {begegnung['name']}")
        if begegnung["notizen"]:
            print(f"  Notizen: {begegnung['notizen']}")
        if not begegnung["monster"]:
            print("  Keine Monster zugeordnet.")
        for monster in begegnung["monster"]:
            print(
                f"  {monster['anzahl']} x {monster['name']}"
                f" | {monster['trefferpunkte']} TP | RK {monster['ruestungsklasse']}"
            )


def begegnung_loeschen(datenbank):
    begegnungs_id, name, _ = eintrag_waehlen(datenbank.begegnungen_auflisten(), "Begegnung")
    print("Dabei werden auch die Monsterzuordnungen dieser Begegnung entfernt.")
    if input(f"Begegnung {name} (ID {begegnungs_id}) löschen? [ja/Nein]: ").strip().lower() == "ja":
        datenbank.begegnung_loeschen(begegnungs_id)
        print("Begegnung gelöscht.")
    else:
        print("Löschen abgebrochen.")


def hauptmenue(datenbank):
    datenbank.datenbank_initialisieren()
    while True:
        print("\nBegegnungsplaner")
        print("1  Monster anlegen oder bearbeiten")
        print("2  Begegnung anlegen oder bearbeiten")
        print("3  Monsteranzahl in einer Begegnung setzen")
        print("4  Alle Monster anzeigen")
        print("5  Alle Begegnungen anzeigen")
        print("6  Monster löschen")
        print("7  Begegnung löschen")
        print("0  Beenden")

        try:
            auswahl = input("Auswahl: ").strip()
            match auswahl:
                case "0":
                    return
                case "1":
                    monster_verwalten(datenbank)
                case "2":
                    begegnung_verwalten(datenbank)
                case "3":
                    monsteranzahl_bearbeiten(datenbank)
                case "4":
                    monster_anzeigen(datenbank)
                case "5":
                    begegnungen_anzeigen(datenbank)
                case "6":
                    monster_loeschen(datenbank)
                case "7":
                    begegnung_loeschen(datenbank)
                case _:
                    print("Gib eine Nummer aus dem Menü ein.")
        except (ValueError, sqlite3.Error) as fehler:
            print(f"Eingabe konnte nicht verarbeitet werden: {fehler}")
        except (EOFError, KeyboardInterrupt):
            print()
            return


if __name__ == "__main__":
    hauptmenue(Begegnungsdatenbank())
