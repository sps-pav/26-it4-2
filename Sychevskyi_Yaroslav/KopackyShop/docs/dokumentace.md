# Dokumentace – KopačkyShop

## 1. Účel
KopačkyShop je školní internetový obchod s fotbalovými kopačkami. Zákazník si v něm
prohlédne katalog, vybere velikost, vloží kopačky do košíku a vytvoří objednávku.
Administrátor spravuje produkty, sklad a stavy objednávek. Zákaznická část i administrace
pracují nad **stejnou databází**, takže změna ceny, skladu nebo stavu objednávky
se v obchodě projeví hned.

## 2. Technologie
| Co | K čemu |
|----|--------|
| Python 3 + Flask | server, stránky, logika obchodu |
| SQLite | databáze (jeden soubor `obchod.db`, žádný server) |
| Werkzeug | hashování hesel (`generate_password_hash`, `check_password_hash`) |
| HTML + Jinja2 | šablony stránek |
| CSS | jeden soubor `static/style.css` |

## 3. Struktura projektu
```
KopackyShop/
├── app.py                 celý backend (stránky, košík, objednávky, admin)
├── db_config.py           cesta k databázi
├── requirements.txt       závislosti (Flask)
├── README.md              rychlý návod
├── databaze/
│   ├── schema.sql         tabulky, omezení, index, pohled
│   ├── data.sql           ukázková data (26 kopaček, velikosti, role)
│   └── dotazy.sql         ukázky pokročilých SQL dotazů
├── templates/             HTML šablony (base.html je společná kostra s navigací)
├── static/
│   ├── style.css          jediný CSS soubor
│   ├── images/            obrázky kopaček (kopacky-<ID>.svg / .jpg)
│   └── diagrams/          ER diagram a 3 vývojové diagramy (PNG)
└── docs/                  dokumentace, manuál, prezentace, přehled
```

## 4. Spuštění a závislosti
1. Nainstaluj Python 3.10 nebo novější.
2. V příkazovém řádku ve složce projektu:
   ```
   py -m venv .venv
   .venv\Scripts\activate
   py -m pip install -r requirements.txt
   py app.py
   ```
3. Otevři http://127.0.0.1:5000. Při prvním spuštění se vytvoří `obchod.db` s ukázkovými daty.

Jediná závislost je **Flask** (Werkzeug a Jinja2 se nainstalují s ním).

Demo účty (heslo `demo1234`): `zakaznik@demo.cz`, `admin@demo.cz`, `sklad@demo.cz`.

## 5. Funkce
**Zákazník:** katalog z databáze (hledání přes `LIKE`, filtr podle povrchu, značky, velikosti nohy
a ceny, řazení podle názvu a ceny), detail s dostupností na skladě, registrace a přihlášení,
košík (přidat, změnit množství, odebrat, celková cena), objednávka s kontrolou skladu
a simulovanou platbou a dopravou, historie vlastních objednávek (zrušit jde jen nová).

**Administrátor (role `admin`):** přidání, úprava a skrytí produktu, změna stavu objednávek
(nová → zaplacená → odeslaná / zrušená), statistiky (tržby podle kategorie, nejprodávanější
produkty, počet a průměrná hodnota objednávek, produkty dražší než průměr).

**Obecně:** 10 stránek se společnou navigací a jedním CSS, stránka „O projektu“ (autor, ER diagram,
3 vývojové diagramy), validace vstupů na serveru, srozumitelné chybové hlášky (404, 403, 405, 500).

## 6. Databáze
![ER diagram](../static/diagrams/er_diagram.png)

Je tu **8 tabulek**: `role`, `uzivatele`, `kategorie`, `produkty`, `velikosti`,
`produkt_velikost`, `objednavky`, `polozky_objednavky`.

### 6.1 Vztahy M:N
- **produkty – velikosti** přes `produkt_velikost`. Vazební tabulka má vlastní atribut `sklad`
  (kolik kusů dané velikosti máme).
- **objednavky – produkty** přes `polozky_objednavky`. Vlastní atributy jsou `mnozstvi`
  a `cena_za_kus`.

### 6.2 Integritní omezení
`CHECK`: `cena >= 0`, `sklad >= 0`, `mnozstvi > 0`, `cena_za_kus >= 0`, `aktivni IN (0,1)`,
`stav` jen z povolených hodnot, `platba` a `doprava` jen z povolených hodnot.
Dále `UNIQUE` (e-mail, název role, název kategorie, číslo velikosti) a `NOT NULL`.

### 6.3 Chování cizích klíčů při mazání
| Cizí klíč | Volba | Proč |
|-----------|-------|------|
| `uzivatele.role_id → role` | RESTRICT | nesmí jít smazat roli, kterou někdo má |
| `produkty.kategorie_id → kategorie` | RESTRICT | kategorie s produkty se nemaže, aby produkty neosiřely |
| `objednavky.uzivatel_id → uzivatele` | RESTRICT | historie objednávek se nesmí ztratit smazáním účtu |
| `polozky_objednavky.objednavka_id → objednavky` | **CASCADE** | položka nemá bez objednávky smysl, s objednávkou se smaže i ona |
| `polozky_objednavky.produkt_id → produkty` | RESTRICT | prodaný produkt se nesmí smazat (proto ho jen skrýváme, `aktivni = 0`) |
| `polozky_objednavky.velikost_id → velikosti` | RESTRICT | stará objednávka musí vědět, jaká velikost se koupila |
| `produkt_velikost.produkt_id → produkty` | RESTRICT | sklad se nemaže potichu spolu s produktem |
| `produkt_velikost.velikost_id → velikosti` | RESTRICT | velikost, která je na skladě, nejde smazat |

Cizí klíče jsou zapnuté příkazem `PRAGMA foreign_keys = ON` při každém připojení.

### 6.4 Transakce
Vytvoření objednávky (`vytvor_objednavku` v `app.py`) běží v jedné transakci:
`BEGIN IMMEDIATE` → vložení objednávky → pro každou položku kontrola skladu, odečtení skladu
a vložení položky → `COMMIT`. Když cokoliv selže (například není dost kusů), provede se
`ROLLBACK` a v databázi nezůstane půlka objednávky ani změněný sklad. Stejně funguje zrušení objednávky
(vrácení kusů na sklad). Vývojový diagram je na stránce „O projektu“.

![Vývojový diagram objednávky](../static/diagrams/tok_objednavky.png)

### 6.5 Historie cen
`polozky_objednavky.cena_za_kus` se uloží v okamžiku nákupu. Když produkt později zdražíme,
staré objednávky zůstanou s původní cenou (součet počítá pohled z uložených cen, ne z tabulky `produkty`).

### 6.6 Pohled (VIEW)
`prehled_objednavek` spočítá celkovou cenu každé objednávky (`SUM(mnozstvi * cena_za_kus)`).
Používá ho stránka „Moje objednávky“ a administrace.

### 6.7 Index
`idx_produkty_znacka` na `produkty(znacka)`. Zrychluje dotaz z katalogu, který filtruje produkty
podle značky (`WHERE p.znacka = ?`), a také výběr seznamu značek.

### 6.8 Pokročilé dotazy
| Dotaz | Kde je |
|-------|--------|
| `LEFT JOIN` + `SUM` + `GROUP BY` – nejprodávanější produkty (i ty s nulovým prodejem) | `admin()` v `app.py` |
| `GROUP BY` + `HAVING` + `SUM` – tržby podle kategorie | `admin()` |
| `COUNT` a `AVG` – počet a průměrná hodnota objednávek (z pohledu) | `admin()` |
| poddotaz s `AVG` – produkty dražší než průměr | `admin()` |
| poddotaz `IN (SELECT ...)` – filtr „velikost nohy“ (jen skladem) | `produkty()` |

Všechny jsou také v souboru `databaze/dotazy.sql`.

### 6.9 Bezpečnost
Všechny dotazy mají parametry (`?`), žádné SQL se neskládá z textu uživatele.
Hesla jsou uložená jen jako hash (Werkzeug, metoda scrypt). Stránky administrace hlídá
dekorátor `vyzaduje_admin`, objednávky a historie dekorátor `vyzaduje_login`.
Zákazník vidí jen své objednávky (`WHERE uzivatel_id = ?`).

### 6.10 Normalizace (BCNF)
Tabulka je v BCNF, když je **každý determinant** (to, co určuje jiné sloupce) **kandidátním klíčem**.

| Tabulka | Klíč | Proč je v BCNF |
|---------|------|----------------|
| `role` | `id` (kandidátní i `nazev`) | všechny sloupce určuje jen klíč |
| `uzivatele` | `id` (kandidátní i `email`) | jméno, heslo a role závisí jen na uživateli; `email` je také klíč |
| `kategorie` | `id` (kandidátní i `nazev`) | jediný další sloupec je název |
| `produkty` | `id` | název, značka, popis, cena, kategorie, obrázek a aktivita popisují právě jeden produkt; žádný jiný sloupec nic neurčuje (název modelu není unikátní, takže nic neurčuje) |
| `velikosti` | `id` (kandidátní i `cislo`) | jediný další sloupec je číslo |
| `produkt_velikost` | (`produkt_id`, `velikost_id`) | `sklad` závisí na dvojici produkt + velikost, jiná závislost tu není |
| `objednavky` | `id` | uživatel, datum, stav, platba a doprava patří jedné objednávce |
| `polozky_objednavky` | `id` | `mnozstvi` a `cena_za_kus` patří jedné položce. `cena_za_kus` **není** určená samotným `produkt_id` (cena se časem mění), proto nejde o porušení |

Značka je v `produkty` uložená jako text. Mohla by být samostatná tabulka, ale BCNF to neporušuje,
protože `znacka` závisí jen na `id` produktu. Pro rozsah projektu jsme ji nechali jednodušší.

## 7. Omezení projektu
- Platba a doprava jsou jen simulace, žádná platební brána.
- Obrázky kopaček jsou vlastní SVG ilustrace (vlastní fotky se dají přidat podle návodu v README).
- Košík je uložený v session prohlížeče, ne v databázi.
- Formuláře nemají CSRF ochranu a web neběží přes HTTPS (pro školní projekt stačí, do ostrého provozu by se musely doplnit).
- Tajný klíč session je výchozí; v provozu se nastavuje proměnnou prostředí `SECRET_KEY`.
- SQLite je vhodná pro malý provoz, ne pro velký počet souběžných zápisů.
- Role `spravce_skladu` existuje v databázi, ale zatím nemá vlastní stránky.

## 8. Kód a verzování
Všechny funkce a hlavní bloky v `app.py` mají komentáře. Commity píšeme s předponou
`feat:`, `fix:`, `docs:` nebo `update:` a popisnou zprávou (například `feat: přidán filtr podle velikosti nohy`).
