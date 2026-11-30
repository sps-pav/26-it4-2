import sqlite3

conn = sqlite3.connect("shift.db")

vysledek = conn.execute(
    "SELECT name FROM sqlite_master WHERE type = 'table'"
)

for radek in vysledek:
    print(radek)

conn.close()