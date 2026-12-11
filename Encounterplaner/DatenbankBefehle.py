import sqlite3
from pathlib import Path

DATENBANKPFAD = Path(__file__).with_name("Begegnungsdaten.db")

TABELLENSCHEMA = """
CREATE TABLE IF NOT EXISTS monsters (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    hit_points INTEGER NOT NULL CHECK (hit_points > 0),
    armor_class INTEGER NOT NULL CHECK (armor_class > 0)
);

CREATE TABLE IF NOT EXISTS encounters (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    notes TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS encounter_monsters (
    encounter_id INTEGER NOT NULL REFERENCES encounters(id) ON DELETE CASCADE,
    monster_id INTEGER NOT NULL REFERENCES monsters(id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (encounter_id, monster_id)
);
"""


class Begegnungsdatenbank:
    def __init__(self, pfad = DATENBANKPFAD):
        self.pfad = Path(pfad).resolve()

    def datenbank_oeffnen(self):
        verbindung = sqlite3.connect(self.pfad)
        verbindung.execute("PRAGMA foreign_keys = ON")
        return verbindung


    def datenbank_initialisieren(self):
        verbindung = self.datenbank_oeffnen()
        try:
            verbindung.executescript(TABELLENSCHEMA)
        finally:
            verbindung.close()


    def monster_anlegen(self, name, trefferpunkte, ruestungsklasse):
        name = self._monsterwerte_pruefen(name, trefferpunkte, ruestungsklasse)

        verbindung = self.datenbank_oeffnen()
        try:
            with verbindung:
                ergebnis = verbindung.execute(
                    "INSERT INTO monsters (name, hit_points, armor_class) VALUES (?, ?, ?)",
                    (name, trefferpunkte, ruestungsklasse),
                )
                return ergebnis.lastrowid
        finally:
            verbindung.close()


    def monster_bearbeiten(
        self, monster_id, name, trefferpunkte, ruestungsklasse
    ):
        name = self._monsterwerte_pruefen(name, trefferpunkte, ruestungsklasse)
        verbindung = self.datenbank_oeffnen()
        try:
            with verbindung:
                ergebnis = verbindung.execute(
                    "UPDATE monsters SET name = ?, hit_points = ?, armor_class = ? WHERE id = ?",
                    (name, trefferpunkte, ruestungsklasse, monster_id),
                )
                if ergebnis.rowcount == 0:
                    raise ValueError(f"Monster mit ID {monster_id} wurde nicht gefunden.")
        finally:
            verbindung.close()

    @staticmethod
    def _monsterwerte_pruefen(name, trefferpunkte, ruestungsklasse):
        name = name.strip()
        if not name:
            raise ValueError("Der Monstername darf nicht leer sein.")
        if type(trefferpunkte) is not int or trefferpunkte < 1:
            raise ValueError("Trefferpunkte müssen eine positive ganze Zahl sein.")
        if type(ruestungsklasse) is not int or ruestungsklasse < 1:
            raise ValueError("Die Rüstungsklasse muss eine positive ganze Zahl sein.")
        return name

    def monster_auflisten(self):
        verbindung = self.datenbank_oeffnen()
        try:
            return verbindung.execute(
                "SELECT id, name, hit_points, armor_class FROM monsters ORDER BY name, id"
            ).fetchall()
        finally:
            verbindung.close()


    def begegnung_anlegen(self, name, notizen = ""):
        name = self._begegnungsname_pruefen(name)

        verbindung = self.datenbank_oeffnen()
        try:
            with verbindung:
                ergebnis = verbindung.execute(
                    "INSERT INTO encounters (name, notes) VALUES (?, ?)", (name, notizen)
                )
                return ergebnis.lastrowid
        finally:
            verbindung.close()


    def begegnung_bearbeiten(self, begegnungs_id, name, notizen):
        name = self._begegnungsname_pruefen(name)
        verbindung = self.datenbank_oeffnen()
        try:
            with verbindung:
                ergebnis = verbindung.execute(
                    "UPDATE encounters SET name = ?, notes = ? WHERE id = ?",
                    (name, notizen, begegnungs_id),
                )
                if ergebnis.rowcount == 0:
                    raise ValueError(f"Begegnung mit ID {begegnungs_id} wurde nicht gefunden.")
        finally:
            verbindung.close()

    @staticmethod
    def _begegnungsname_pruefen(name):
        name = name.strip()
        if not name:
            raise ValueError("Der Name der Begegnung darf nicht leer sein.")
        return name

    def begegnungen_auflisten(self):
        verbindung = self.datenbank_oeffnen()
        try:
            return verbindung.execute(
                "SELECT id, name, notes FROM encounters ORDER BY name, id"
            ).fetchall()
        finally:
            verbindung.close()


    def monsteranzahl_setzen(self, begegnungs_id, monster_id, anzahl):
        if type(anzahl) is not int or anzahl < 1:
            raise ValueError("Die Anzahl muss eine positive ganze Zahl sein.")

        verbindung = self.datenbank_oeffnen()
        try:
            with verbindung:
                verbindung.execute(
                    """
                    INSERT INTO encounter_monsters (encounter_id, monster_id, quantity)
                    VALUES (?, ?, ?)
                    ON CONFLICT (encounter_id, monster_id)
                    DO UPDATE SET quantity = excluded.quantity
                    """,
                    (begegnungs_id, monster_id, anzahl),
                )
        finally:
            verbindung.close()


    def begegnungsmonster_auflisten(self, begegnungs_id):
        verbindung = self.datenbank_oeffnen()
        try:
            return verbindung.execute(
                """
                SELECT monsters.id, monsters.name, monsters.hit_points,
                       monsters.armor_class, encounter_monsters.quantity
                FROM encounter_monsters
                JOIN monsters ON monsters.id = encounter_monsters.monster_id
                WHERE encounter_monsters.encounter_id = ?
                ORDER BY monsters.name, monsters.id
                """,
                (begegnungs_id,),
            ).fetchall()
        finally:
            verbindung.close()


    def monster_loeschen(self, monster_id):
        verbindung = self.datenbank_oeffnen()
        try:
            with verbindung:
                verbindung.execute(
                    "DELETE FROM encounter_monsters WHERE monster_id = ?", (monster_id,)
                )
                ergebnis = verbindung.execute("DELETE FROM monsters WHERE id = ?", (monster_id,))
                if ergebnis.rowcount == 0:
                    raise ValueError(f"Monster mit ID {monster_id} wurde nicht gefunden.")
        finally:
            verbindung.close()

    def begegnung_loeschen(self, begegnungs_id):
        verbindung = self.datenbank_oeffnen()
        try:
            with verbindung:
                ergebnis = verbindung.execute(
                    "DELETE FROM encounters WHERE id = ?", (begegnungs_id,)
                )
                if ergebnis.rowcount == 0:
                    raise ValueError(f"Begegnung mit ID {begegnungs_id} wurde nicht gefunden.")
        finally:
            verbindung.close()

    def begegnungsuebersicht_laden(self):
        verbindung = self.datenbank_oeffnen()
        try:
            zeilen = verbindung.execute(
                """
                SELECT encounters.id, encounters.name, encounters.notes,
                       monsters.id, monsters.name, monsters.hit_points,
                       monsters.armor_class, encounter_monsters.quantity
                FROM encounters
                LEFT JOIN encounter_monsters ON encounter_monsters.encounter_id = encounters.id
                LEFT JOIN monsters ON monsters.id = encounter_monsters.monster_id
                ORDER BY encounters.name, encounters.id, monsters.name, monsters.id
                """
            ).fetchall()
        finally:
            verbindung.close()

        begegnungen = {}
        for begegnungs_id, name, notizen, monster_id, monstername, tp, rk, anzahl in zeilen:
            if begegnungs_id not in begegnungen:
                begegnungen[begegnungs_id] = {
                    "id": begegnungs_id,
                    "name": name,
                    "notizen": notizen,
                    "monster": [],
                }
            if monster_id is not None:
                begegnungen[begegnungs_id]["monster"].append({
                    "id": monster_id,
                    "name": monstername,
                    "trefferpunkte": tp,
                    "ruestungsklasse": rk,
                    "anzahl": anzahl,
                })

        return list(begegnungen.values())


_standarddatenbank = Begegnungsdatenbank()
datenbank_oeffnen = _standarddatenbank.datenbank_oeffnen
datenbank_initialisieren = _standarddatenbank.datenbank_initialisieren
monster_anlegen = _standarddatenbank.monster_anlegen
monster_auflisten = _standarddatenbank.monster_auflisten
begegnung_anlegen = _standarddatenbank.begegnung_anlegen
begegnungen_auflisten = _standarddatenbank.begegnungen_auflisten
monsteranzahl_setzen = _standarddatenbank.monsteranzahl_setzen
begegnungsmonster_auflisten = _standarddatenbank.begegnungsmonster_auflisten


if __name__ == "__main__":
    _standarddatenbank.datenbank_initialisieren()
    print(f"Datenbank bereit: {_standarddatenbank.pfad}")
