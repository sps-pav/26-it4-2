# Přehled projektu – KopačkyShop

## 1. Struktura kódu
Celý backend je v jednom souboru `app.py`, rozdělený do bloků:

| Blok | Funkce |
|------|--------|
| Příprava | `db()` (připojení, zapnuté cizí klíče), `priprav_db()` (vytvoří tabulky a demo data), `obrazek_produktu()` |
| Pomocné | `cele_cislo()` (bezpečný převod čísla), `vyzaduje_login`, `vyzaduje_admin` (dekorátory), `kosik_data()`, `polozky_kosiku()` |
| Katalog | `index()`, `produkty()` (hledání, filtry, řazení), `detail()` |
| Účty | `registrace()`, `prihlaseni()`, `odhlaseni()` |
| Košík | `pridat_kosik()`, `kosik()`, `upravit_kosik()` |
| Objednávky | `vytvor_objednavku()` (transakce), `objednat()`, `moje_objednavky()`, `zrusit_objednavku()` |
| Administrace | `admin()`, `admin_produkt()`, `admin_skryt()`, `admin_stav()` |
| Ostatní | `o_projektu()`, `chyba()` (chybové stránky), spuštění aplikace |

Šablony v `templates/` dědí z `base.html` (nadpis, menu, patička). Vzhled je v `static/style.css`.

## 2. Datové toky
```
Prohlížeč --(formulář/odkaz)--> Flask route v app.py
        --(parametrizovaný SQL)--> SQLite (obchod.db)
        <--(řádky)-- app.py --(render_template)--> HTML šablona --> Prohlížeč
```
- **Katalog:** formulář (GET) → `produkty()` složí SQL s parametry → šablona `produkty.html`.
- **Košík:** žije v `session` (klíč `produkt:velikost` → množství). Cena a sklad se při zobrazení vždy znovu čtou z databáze.
- **Objednávka:** košík → `vytvor_objednavku()` → jedna transakce (objednávka, položky, sklad) → vyprázdnění košíku.
- **Admin → obchod:** admin zapisuje do stejných tabulek, ze kterých čte zákaznická část, proto se změny projeví hned.

Přehled stránek: `/`, `/produkty`, `/produkt/<id>`, `/registrace`, `/prihlaseni`, `/kosik`, `/objednat`,
`/moje-objednavky`, `/admin`, `/o-projektu`. Akce (POST): `/odhlaseni`, `/do-kosiku/<id>`, `/kosik/upravit`,
`/zrusit-objednavku/<id>`, `/admin/produkt`, `/admin/skryt/<id>`, `/admin/stav/<id>`.

## 3. Technologie
Python 3, Flask (včetně Werkzeug a Jinja2), SQLite, HTML, CSS. Jediná závislost v `requirements.txt` je Flask.

## 4. Jak začít s vývojem
1. Spusť projekt podle manuálu (`py app.py`).
2. Nové stránky: přidej funkci s `@app.route(...)` do `app.py` a šablonu do `templates/` (`{% extends 'base.html' %}`).
3. Změna databáze: uprav `databaze/schema.sql`, smaž `obchod.db` a spusť aplikaci znovu.
4. Nové kopačky: přidej řádek do `databaze/data.sql` (nebo použij administraci) a obrázek `static/images/kopacky-<ID>.jpg`.
5. Každý dotaz do databáze s parametry (`?`), nikdy ne skládat SQL z řetězců.
6. Commity: `feat:`, `fix:`, `docs:`, `update:` + popis.

## 5. Rizika
| Riziko | Dopad / řešení |
|--------|----------------|
| výchozí `SECRET_KEY` | v provozu nastavit vlastní přes proměnnou prostředí |
| žádná CSRF ochrana, žádné HTTPS | do ostrého provozu doplnit |
| SQLite a mnoho souběžných zápisů | pro větší provoz přejít na jinou databázi; objednávka používá `BEGIN IMMEDIATE`, aby se neprodal poslední kus dvakrát |
| košík jen v session | po vypršení session se ztratí |
| smazání `obchod.db` | smaže i všechny objednávky a účty |
| role `spravce_skladu` bez funkcí | zatím jen v databázi, dopsat stránky |
