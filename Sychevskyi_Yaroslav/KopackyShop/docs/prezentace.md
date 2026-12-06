# KopačkyShop – prezentace

---
## 1. Problém
- Fotbalisté si kopačky obvykle vybírají v kamenných obchodech nebo na velkých e-shopech, kde je těžké najít model v **přesné velikosti a ceně**.
- Malý obchod potřebuje jednoduchou evidenci skladu a objednávek, bez drahého systému.

---
## 2. Řešení
- Webový obchod **KopačkyShop**: katalog, košík, objednávky.
- Zákazník filtruje podle povrchu, značky, **velikosti nohy** a ceny a vidí, co je skladem.
- Administrátor spravuje produkty, sklad a objednávky v jedné aplikaci nad jednou databází.

---
## 3. Cílová skupina
- Hráči amatérských a mládežnických týmů a jejich rodiče.
- Malý obchod nebo klub, který chce prodávat vybavení online.

---
## 4. Přínos
- Rychlé hledání správných kopaček (filtr velikosti ukáže jen to, co je skladem).
- Sklad se při objednávce odečítá automaticky, nikdy se neprodá víc kusů, než je skladem.
- Staré objednávky drží původní cenu, i když produkt zdražíme.
- Hesla jsou uložená bezpečně (hash).

---
## 5. Ukázka
1. Katalog → filtr: velikost 43, značka Nike.
2. Detail → tabulka skladu → přidat do košíku.
3. Košík → změna množství → objednávka.
4. Administrace → změna stavu na „zaplacená“ a „odeslaná“, přehled tržeb.

---
## 6. Jak je to postavené
- Python (Flask), SQLite, HTML a jeden CSS soubor.
- 8 tabulek, 2 vztahy M:N, pohled, index, transakce při objednávce.
- Vstupy se kontrolují na serveru, SQL dotazy jsou parametrizované.

---
## 7. Možnosti rozvoje
- Skutečná platební brána a e-maily o objednávkách.
- Vlastní fotky a více obrázků u produktu.
- Samostatná tabulka značek, hodnocení a recenze.
- Stránky pro roli správce skladu.
- CSRF ochrana a provoz přes HTTPS.
