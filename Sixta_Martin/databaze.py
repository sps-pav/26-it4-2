"""
Práce s databází (SQLite)
Všechno, co sahá do databáze, je v tomhle souboru.

Základní funkce:
    nacti_vse(sql, hodnoty)    → SELECT, vrátí seznam řádků
    nacti_jeden(sql, hodnoty)  → SELECT, vrátí jeden řádek (nebo None)
    zapis(sql, hodnoty)        → INSERT / UPDATE / DELETE

Místo hodnot píšu do SQL otazníky ? a hodnoty dávám zvlášť:
    nacti_jeden("SELECT * FROM produkt WHERE id = ?", [3])
Databáze je pak bere jen jako hodnoty, ne jako příkaz (ochrana proti SQL injection).
"""

import os
import sqlite3

# Kde co leží:
SLOZKA = os.path.dirname(os.path.abspath(__file__))   # složka projektu (ta, kde je tenhle soubor)
SOUBOR_DB = os.path.join(SLOZKA, "hebka.db")          # soubor s databází
SLOZKA_SQL = os.path.join(SLOZKA, "databaze")         # složka se schema.sql a data.sql

# Čísla stavů objednávky (stejná jako v tabulce stav_objednavky)
STAV_NOVA = 1
STAV_ZAPLACENA = 2
STAV_ODESLANA = 3
STAV_ZRUSENA = 4

# Z jakého stavu se dá přepnout na jaký. Odeslaná a zrušená se už měnit nedají.
POVOLENE_ZMENY_STAVU = {
    STAV_NOVA: [STAV_ZAPLACENA, STAV_ZRUSENA],
    STAV_ZAPLACENA: [STAV_ODESLANA, STAV_ZRUSENA],
    STAV_ODESLANA: [],
    STAV_ZRUSENA: [],
}


def pripoj():
    """Otevře spojení s databází."""
    spojeni = sqlite3.connect(SOUBOR_DB)
    spojeni.row_factory = sqlite3.Row             # sloupce jde číst podle názvu: radek["nazev"]
    spojeni.execute("PRAGMA foreign_keys = ON")   # zapne kontrolu cizích klíčů
    return spojeni


def nacti_vse(sql, hodnoty=[]):
    """Spustí SELECT a vrátí všechny řádky."""
    spojeni = pripoj()
    radky = spojeni.execute(sql, hodnoty).fetchall()
    spojeni.close()
    return radky


def nacti_jeden(sql, hodnoty=[]):
    """Spustí SELECT a vrátí první řádek. Když nic nenajde, vrátí None."""
    spojeni = pripoj()
    radek = spojeni.execute(sql, hodnoty).fetchone()
    spojeni.close()
    return radek


def zapis(sql, hodnoty=[]):
    """Spustí INSERT, UPDATE nebo DELETE a uloží změnu. Vrátí číslo nového řádku."""
    spojeni = pripoj()
    kurzor = spojeni.execute(sql, hodnoty)
    spojeni.commit()
    spojeni.close()
    return kurzor.lastrowid


# =====================================================================
#  TRANSAKCE
#  Transakce = několik změn v databázi, které musí projít všechny, nebo žádná.
#  Všechny tři funkce níž mají stejný vzor:
#
#     try:                    ← "zkus udělat tohle":
#         BEGIN                  začátek transakce
#         ... příkazy ...
#         COMMIT                 všechno prošlo → ulož
#     except:                 ← "když se cokoli pokazilo":
#         ROLLBACK               vrať všechno zpátky, jako by se nic nestalo
#         raise                  a pošli chybu dál, ať ji web ukáže uživateli
#
#  "raise ValueError(...)" = schválně vyvolám chybu s vlastní hláškou
#  (třeba když není dost kusů na skladě).
# =====================================================================

def vytvor_objednavku(uzivatel_id, kosik, doprava_id, platba, adresa):
    """
    Vytvoří objednávku z košíku. Košík vypadá takhle: {"3": 2, "5": 1}
    (číslo produktu: počet kusů). Vrátí číslo nové objednávky.
    Když nějakého produktu není dost, vyhodí ValueError a neuloží se NIC.
    """
    spojeni = pripoj()
    try:
        spojeni.execute("BEGIN")

        doprava = spojeni.execute("SELECT cena_kc FROM zpusob_dopravy WHERE id = ?", [doprava_id]).fetchone()
        if doprava is None:
            raise ValueError("Vyber způsob dopravy.")

        # 1) Objednávka. Cena dopravy se uloží taková, jaká je dnes.
        kurzor = spojeni.execute(
            "INSERT INTO objednavka (uzivatel_id, doprava_id, cena_dopravy_kc, platba, adresa) VALUES (?, ?, ?, ?, ?)",
            [uzivatel_id, doprava_id, doprava["cena_kc"], platba, adresa],
        )
        objednavka_id = kurzor.lastrowid

        # 2) Každý produkt z košíku
        for produkt_id in kosik:
            mnozstvi = kosik[produkt_id]
            produkt = spojeni.execute(
                "SELECT nazev, cena_kc FROM produkt WHERE id = ? AND je_aktivni = 1", [produkt_id]
            ).fetchone()
            if produkt is None:
                raise ValueError("Jeden produkt z košíku už není v nabídce.")

            # Ubereme ze skladu, ale jen když je dost kusů (sklad >= počet).
            # rowcount = kolik řádků se změnilo. 0 znamená, že kusů nebylo dost.
            kurzor = spojeni.execute(
                "UPDATE produkt SET sklad = sklad - ? WHERE id = ? AND sklad >= ?",
                [mnozstvi, produkt_id, mnozstvi],
            )
            if kurzor.rowcount == 0:
                raise ValueError("Produktu " + produkt["nazev"] + " už není na skladě dost kusů.")

            # Položka si pamatuje dnešní cenu (kdyby produkt později zdražil)
            spojeni.execute(
                "INSERT INTO polozka_objednavky (objednavka_id, produkt_id, mnozstvi, cena_za_kus_kc) VALUES (?, ?, ?, ?)",
                [objednavka_id, produkt_id, mnozstvi, produkt["cena_kc"]],
            )

        spojeni.commit()      # všechno prošlo → uložit
    except Exception:
        spojeni.rollback()    # něco se pokazilo → vrátit všechno zpět
        spojeni.close()
        raise                 # a poslat chybu dál, web ji ukáže

    spojeni.close()
    return objednavka_id


def uloz_produkt(produkt_id, udaje, kategorie):
    """
    Uloží produkt z administrace i s jeho kategoriemi.
    produkt_id = None → nový produkt, jinak úprava existujícího.
    """
    hodnoty = [udaje["nazev"], udaje["popis"], udaje["cena_kc"], udaje["sklad"], udaje["objem_ml"],
               udaje["hlavni_slozka"], udaje["pouziti"], udaje["obrazek"], udaje["je_aktivni"]]
    spojeni = pripoj()
    try:
        spojeni.execute("BEGIN")

        if produkt_id is None:
            kurzor = spojeni.execute(
                "INSERT INTO produkt (nazev, popis, cena_kc, sklad, objem_ml, hlavni_slozka, pouziti, obrazek, je_aktivni) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", hodnoty)
            produkt_id = kurzor.lastrowid
        else:
            spojeni.execute(
                "UPDATE produkt SET nazev = ?, popis = ?, cena_kc = ?, sklad = ?, objem_ml = ?, "
                "hlavni_slozka = ?, pouziti = ?, obrazek = ?, je_aktivni = ? WHERE id = ?", hodnoty + [produkt_id])

        # Kategorie (vztah M:N): staré zařazení smažu a vložím nové
        spojeni.execute("DELETE FROM produkt_kategorie WHERE produkt_id = ?", [produkt_id])
        for kategorie_id in kategorie:
            spojeni.execute("INSERT INTO produkt_kategorie (produkt_id, kategorie_id) VALUES (?, ?)",
                            [produkt_id, kategorie_id])

        spojeni.commit()
    except Exception:
        spojeni.rollback()
        spojeni.close()
        raise

    spojeni.close()


def zmen_stav_objednavky(objednavka_id, novy_stav):
    """Změní stav objednávky. Při zrušení vrátí zboží na sklad."""
    spojeni = pripoj()
    try:
        spojeni.execute("BEGIN")

        objednavka = spojeni.execute("SELECT stav_id FROM objednavka WHERE id = ?", [objednavka_id]).fetchone()
        if objednavka is None:
            raise ValueError("Objednávka neexistuje.")
        if novy_stav not in POVOLENE_ZMENY_STAVU[objednavka["stav_id"]]:
            raise ValueError("Tuhle změnu stavu nejde udělat.")

        spojeni.execute("UPDATE objednavka SET stav_id = ? WHERE id = ?", [novy_stav, objednavka_id])

        if novy_stav == STAV_ZRUSENA:
            # Zrušení: kusy z objednávky vrátíme na sklad
            polozky = spojeni.execute(
                "SELECT produkt_id, mnozstvi FROM polozka_objednavky WHERE objednavka_id = ?", [objednavka_id]
            ).fetchall()
            for polozka in polozky:
                spojeni.execute("UPDATE produkt SET sklad = sklad + ? WHERE id = ?",
                                [polozka["mnozstvi"], polozka["produkt_id"]])

        spojeni.commit()
    except Exception:
        spojeni.rollback()
        spojeni.close()
        raise

    spojeni.close()


def vytvor_databazi():
    """
    Když soubor hebka.db ještě neexistuje, vytvoří ho ze schema.sql a data.sql.
    (Chceš původní data? Smaž hebka.db a spusť web znovu.)
    """
    if os.path.exists(SOUBOR_DB):
        return

    spojeni = sqlite3.connect(SOUBOR_DB)
    for nazev in ["schema.sql", "data.sql"]:
        soubor = open(os.path.join(SLOZKA_SQL, nazev), encoding="utf-8")
        spojeni.executescript(soubor.read())
        soubor.close()
    spojeni.close()
    print("Databáze byla vytvořena.")
