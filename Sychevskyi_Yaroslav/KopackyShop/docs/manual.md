# Manuál – KopačkyShop

## 1. Spuštění
1. Nainstaluj Python 3.10 nebo novější.
2. Otevři příkazový řádek ve složce `KopackyShop`.
3. Spusť postupně:
   ```
   py -m venv .venv
   .venv\Scripts\activate
   py -m pip install -r requirements.txt
   py app.py
   ```
4. Otevři v prohlížeči http://127.0.0.1:5000.

Při prvním spuštění se sama vytvoří databáze `obchod.db` s ukázkovými kopačkami a účty.
Když chceš začít znovu s čistými daty, vypni aplikaci, smaž soubor `obchod.db` a spusť ji znovu.

## 2. Demo účty
| Role | E-mail | Heslo |
|------|--------|-------|
| zákazník | zakaznik@demo.cz | demo1234 |
| administrátor | admin@demo.cz | demo1234 |

## 3. Jak vypadá web
Nahoře je nadpis a menu: **Domů | Katalog | Košík | O projektu | Přihlášení | Registrace**.
Po přihlášení přibude **Moje objednávky** a pro administrátora **Administrace**.
Dole je patička. Zprávy o úspěchu nebo chybě se ukazují ve žlutém pruhu pod menu.

| Stránka | Co na ní je |
|---------|-------------|
| Domů | uvítání, hledání, šest nejnovějších kopaček |
| Katalog | všechny kopačky, hledání, filtry, řazení |
| Detail | popis, cena, tabulka skladu podle velikostí, nákup |
| Košík | položky, změna množství, odebrání, celková cena |
| Objednávka | shrnutí, výběr platby a dopravy |
| Moje objednávky | historie, stav, možnost zrušit novou objednávku |
| Administrace | statistiky, správa produktů a objednávek |
| O projektu | autor, ER diagram, vývojové diagramy |

## 4. Příklady použití

### Nákup kopaček
1. Klikni na **Katalog**. Vyber velikost nohy (například 43) a klikni na **Filtrovat**. Zobrazí se jen kopačky skladem v této velikosti.
2. U vybraných kopaček klikni na **Detail**.
3. Vyber velikost a množství a klikni na **Přidat do košíku**.
4. V **Košíku** můžeš změnit množství (tlačítko **Změnit**) nebo položku **Odebrat**. Dole je celková cena.
5. Klikni na **Pokračovat k objednávce**. Když nejsi přihlášený, web tě pošle na přihlášení.
6. Vyber platbu a dopravu a klikni na **Potvrdit objednávku**. Platba je jen simulace.
7. Objednávku najdeš v **Moje objednávky**. Dokud je ve stavu `nova`, jde zrušit, kusy se vrátí na sklad.

### Hledání a filtrování
V katalogu se dají kombinovat: text (název, značka, popis), povrch (lisovky, turfy, sálovky), značka,
velikost nohy, cena od–do a řazení (název, nejlevnější, nejdražší). **Zrušit filtry** vrátí vše do původního stavu.

### Práce administrátora
1. Přihlas se jako `admin@demo.cz` a otevři **Administraci**.
2. **Nový produkt:** vyplň formulář (název, značka, popis, cena, kategorie, velikost a sklad) a ulož.
   Sklad se nastavuje pro jednu vybranou velikost, další velikosti přidáš dalším uložením.
3. **Úprava:** v tabulce produktů klikni na **Upravit**, formulář se předvyplní.
4. **Skrýt:** tlačítko **Skrýt** produkt odstraní z obchodu (nesmaže se, kvůli starým objednávkám). **Zobrazit** ho vrátí.
5. **Objednávky:** v tabulce vyber nový stav a klikni na **Změnit**. Zrušená objednávka vrátí kusy na sklad a už nejde obnovit.
6. Nahoře je přehled: tržby, tržby podle kategorie, nejprodávanější produkty, počet a průměr objednávek.

## 5. Chybové stavy
| Situace | Co web ukáže |
|---------|--------------|
| špatný e-mail nebo heslo při přihlášení | „Nesprávný e-mail nebo heslo.“ |
| registrace s prázdným jménem, špatným e-mailem nebo heslem kratším než 6 znaků | „Vyplň jméno, platný e-mail a heslo alespoň 6 znaků.“ |
| e-mail už existuje | „Tento e-mail už někdo používá.“ |
| velikost nebo produkt neexistuje | „Neplatná velikost nebo produkt.“ |
| záporné nebo nulové množství, nebo víc kusů než je skladem | „Neplatné množství nebo nedostatek kusů.“ |
| objednávka s prázdným košíkem nebo špatnou platbou | „Zkontroluj košík, platbu a dopravu.“ |
| kopačky mezitím došly | „Některé kopačky už nejsou v požadovaném množství skladem.“ (nic se neuloží) |
| nepřihlášený chce objednat | přesměrování na přihlášení |
| zákazník otevře `/admin` | stránka „Sem smí jen administrátor.“ (403) |
| neexistující stránka nebo produkt | „Stránku nebo produkt jsme nenašli.“ (404) |
| akce, která se v prohlížeči nedá otevřít přímo | „Tuhle akci tady nejde provést.“ (405) |
| administrátor zadá prázdné pole nebo zápornou cenu | „Vyplň všechna pole. Cena a sklad nesmí být záporné.“ |
| neočekávaná chyba | „Něco se pokazilo. Zkus to prosím znovu.“ (500) |

## 6. Vlastní fotky kopaček
Fotku ulož do `static/images/` pod názvem `kopacky-<ID>.jpg` (například `kopacky-5.jpg`, funguje i `.png` a `.webp`).
Má přednost před původním obrázkem `.svg`. ID produktu je vidět v tabulce produktů v administraci.
