Přehled projektu

1. Struktura kódu
Celý backend je v jednom souboru app.py, kde jsou funkce pro přípravu databáze, katalog, účty, košík, objednávky a administraci. Vzhled stránek je v HTML šablonách ve složce templates/ a styly jsou v jednom souboru static/style.css.

2. Jak to funguje
Uživatel klikne na stránce nebo odešle formulář, backend v Pythonu (Flask) si vytáhne data z databáze SQLite a pošle je zpět do HTML šablony. Košík je uložený v session, ale ceny a sklad se vždy berou aktuální z databáze. Když se vytvoří objednávka, odečtou se kusy ze skladu a košík se vyprázdní. Změny od admina se projeví hned, protože pracuje se stejnou databází.

3. Technologie
Používám Python 3, Flask, databázi SQLite, HTML a CSS.

4. Rizika a nedodělky
Web je dělaný jako školní projekt, takže nemá ochranu. Košík se po zavření prohlížeče smaže. Také když se smaže soubor obchod.db, zmizí i všechny objednávky a účty.