"""
Automatické testy (unittest)
Spuštění ze složky projektu:   python -m unittest -v

Testy nepoužívají skutečnou databázi hebka.db, ale testovací kopii
v dočasné složce. Před každým testem se vytvoří znovu.
"""

import os
import sqlite3
import tempfile
import unittest

import databaze

# Testovací databáze místo hebka.db (musí být nastavená dřív, než se načte app.py)
databaze.SOUBOR_DB = os.path.join(tempfile.gettempdir(), "hebka_test.db")

from app import app


def sklad(produkt_id):
    """Kolik kusů produktu je na skladě."""
    return databaze.nacti_jeden("SELECT sklad FROM produkt WHERE id = ?", [produkt_id])["sklad"]


class TestEshop(unittest.TestCase):

    def setUp(self):
        """Před každým testem: čerstvá testovací databáze a 'falešný prohlížeč'."""
        if os.path.exists(databaze.SOUBOR_DB):
            os.remove(databaze.SOUBOR_DB)
        databaze.vytvor_databazi()
        self.prohlizec = app.test_client()

    # ---------- Testy nad databází ----------

    def test_objednavka_odecte_sklad(self):
        """Objednávka uloží položky s cenou a sníží sklad."""
        puvodne = sklad(1)   # čisticí gel za 249 Kč
        cislo = databaze.vytvor_objednavku(1, {"1": 2}, 1, "dobirka", "Jan Novák, Hlavní 12, Kladno")

        polozka = databaze.nacti_jeden("SELECT * FROM polozka_objednavky WHERE objednavka_id = ?", [cislo])
        self.assertEqual(polozka["mnozstvi"], 2)
        self.assertEqual(polozka["cena_za_kus_kc"], 249)
        self.assertEqual(sklad(1), puvodne - 2)

    def test_malo_zbozi_neulozi_nic(self):
        """Když něčeho není dost, neuloží se nic (ROLLBACK)."""
        pocet_pred = databaze.nacti_jeden("SELECT COUNT(*) AS n FROM objednavka")["n"]
        puvodne = sklad(1)

        # gel je v pořádku, ale krému na oči jsou jen 4 ks a chceme 50
        with self.assertRaises(ValueError):
            databaze.vytvor_objednavku(1, {"1": 1, "9": 50}, 1, "dobirka", "Jan Novák, Hlavní 12, Kladno")

        pocet_po = databaze.nacti_jeden("SELECT COUNT(*) AS n FROM objednavka")["n"]
        self.assertEqual(pocet_po, pocet_pred)   # žádná nová objednávka
        self.assertEqual(sklad(1), puvodne)      # sklad gelu se nezměnil

    def test_prodany_produkt_nejde_smazat(self):
        """ON DELETE RESTRICT: produkt ze staré objednávky smazat nejde."""
        with self.assertRaises(sqlite3.IntegrityError):
            databaze.zapis("DELETE FROM produkt WHERE id = 3")

    # ---------- Testy webu ----------

    def test_stranky_funguji(self):
        """Stránky se načtou, neexistující produkt dá 404."""
        for adresa in ["/", "/katalog", "/produkt/1", "/doprava", "/o-projektu", "/kosik"]:
            self.assertEqual(self.prohlizec.get(adresa).status_code, 200)
        self.assertEqual(self.prohlizec.get("/produkt/999").status_code, 404)

    def test_hledani(self):
        """Hledání najde produkt podle hlavní složky, SQL injection nic nenajde."""
        stranka = self.prohlizec.get("/katalog?hledat=kofein").get_data(as_text=True)
        self.assertIn("Nalezeno produktů: 1", stranka)

        stranka = self.prohlizec.get("/katalog?hledat=' OR 1=1 --").get_data(as_text=True)
        self.assertIn("Nalezeno produktů: 0", stranka)

    def test_administrace_jen_pro_admina(self):
        """Zákazník do administrace nesmí, admin ano."""
        self.prohlizec.post("/prihlaseni", data={"email": "jan.novak@example.com", "heslo": "heslo123"})
        self.assertEqual(self.prohlizec.get("/admin").status_code, 403)

        self.prohlizec.get("/odhlaseni")
        self.prohlizec.post("/prihlaseni", data={"email": "admin@hebka.example", "heslo": "admin123"})
        self.assertEqual(self.prohlizec.get("/admin").status_code, 200)


if __name__ == "__main__":
    unittest.main()
