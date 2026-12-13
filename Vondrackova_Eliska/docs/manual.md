# Uživatelský manuál – Listnatec (2. kontrolní bod)

## 1. Spuštění aplikace
1. Nainstalujte Flask (`pip install flask`).
2. Spusťte aplikaci příkazem `python app.py` (databáze `database/listnatec.db` se při prvním spuštění vytvoří automaticky).

## 2. Katalog a detail produktu
- V sekci **Katalog** lze filtrovat květiny podle kategorie, vyhledávat podle názvu či popisu a řadit podle názvu nebo ceny.
- Po kliknutí na **Zobrazit detail** se zobrazí podrobnosti o péči (světlo, zálivka, teplota) a aktuální skladová zásoba.

## 3. Registrace a přihlášení
- Přes **Registrace** vytvoříte nový uživatelský účet (heslo se ukládá pouze jako hash).
- Přes **Přihlášení** se přihlásíte do svého účtu.

## 4. Košík a vytvoření objednávky
- Z detailu produktu lze přidat vybraný počet kusů do košíku.
- V **Košíku** lze položky odebírat a pokračovat k vytvoření objednávky – objednat lze **s účtem i bez registrace** (stačí vyplnit kontaktní e-mail a dodací údaje). Objednávka se uloží v databázové transakci včetně odečtení skladových zásob.
