
import sqlite3

# Připojení k databázi SHIFT
conn = sqlite3.connect("shift.db")

# Zapnutí kontroly cizích klíčů
conn.execute("PRAGMA foreign_keys = ON")

# Načtení SQL schématu ze souboru
with open("schema.sql", "r", encoding="utf-8") as soubor:
    sql = soubor.read()

# Vytvoření všech tabulek
conn.executescript(sql)

# Uložení změn a ukončení připojení
conn.commit()
conn.close()

print("Databáze SHIFT byla úspěšně vytvořena!")
