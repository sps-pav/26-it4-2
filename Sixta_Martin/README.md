# 🧴 Hebká – e-shop s pleťovou kosmetikou

Maturitní projekt IT4 · **Martin Sixta** · 2026/27 · **varianta B (e-shop)**

## Téma

Webový obchod s pleťovou kosmetikou (skin care): čištění, hydratace, séra, ochrana
před sluncem, masky, péče o oči a rty. Zákazník si vybere v katalogu, vloží do košíku
a objedná. Administrátor spravuje produkty a objednávky. Je to školní projekt,
nic se doopravdy neplatí ani neposílá. Produkty i značka jsou vymyšlené.

**Technologie:** Python 3 + Flask, HTML + jeden CSS soubor, databáze SQLite.

---

## Jak to spustit

### Nejjednodušší způsob: dvojklik

| Počítač | Na co dvakrát kliknout |
|---------|------------------------|
| Windows (škola) | `spustit_windows.bat` |
| Mac | `spustit_mac.command` (když nejde otevřít, v terminálu nejdřív `chmod +x spustit_mac.command`) |

Otevře se černé okno, první spuštění chvilku trvá (instaluje se Flask a vytvoří databáze).
Až se objeví `Running on http://127.0.0.1:8000`, otevři v prohlížeči:

### 👉 http://127.0.0.1:8000

Vypnutí: zavři to černé okno (nebo v něm zmáčkni `Ctrl + C`).

### Účty na vyzkoušení

| E-mail | Heslo |
|--------|-------|
| `jan.novak@example.com` | `heslo123` |
| `admin@hebka.example` | `admin123` |

Další účty jsou v `docs/manual.md`, vlastní si vytvoříš přes Registraci.

### Ručně přes terminál

**Windows**
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

**Mac**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

### Když to nejde

| Chyba | Co s tím |
|-------|----------|
| `'python' is not recognized…` | Python není nainstalovaný. Stáhni ho z python.org a při instalaci zaškrtni **Add Python to PATH**. |
| `No module named 'flask'` | Nenainstaloval se Flask. Zapni `.venv` a spusť `pip install -r requirements.txt`. |
| `Address already in use` | Web už běží v jiném okně. Zavři ho, nebo v `app.py` na posledním řádku změň `port=8000` třeba na `port=8001`. |
| Změnil(a) jsem `data.sql`, ale web ukazuje stará data | Databáze se vytváří jen jednou. Vypni web, smaž soubor `hebka.db` a spusť znovu. |

---

## Co je hotové

| Požadavek ze zadání | Kde to najdeš |
|---------------------|---------------|
| **1. bod:** téma, kostra webu s navigací | tento soubor, `app.py`, `templates/`, `static/styl.css` |
| **1. bod:** datové toky, návrh všech tabulek, ER diagram | `docs/navrh.md`, `static/datovy_tok.svg`, `databaze/schema.sql`, `databaze/er_diagram.md` (obrázky i na stránce O projektu) |
| vzorová data (INSERT, min. 3 v každé tabulce) | `databaze/data.sql` |
| SELECT dotazy (JOIN, LEFT JOIN, WHERE, ORDER BY, GROUP BY, HAVING, LIKE, poddotaz, SUM/COUNT/AVG) | `databaze/dotazy.sql` |
| katalog z DB: filtr podle kategorie, hledání (LIKE), řazení | `app.py` → `katalog()`, `templates/katalog.html` |
| detail produktu | `app.py` → `detail_produktu()`, `templates/produkt.html` |
| registrace a přihlášení, hesla jen jako hash | `app.py` → `registrace()`, `prihlaseni()` |
| košík (přidat, změnit počet, odebrat, celková cena) | `app.py` → část KOŠÍK, `templates/kosik.html` |
| objednávka **v jedné transakci** (objednávka + položky + odečtení skladu, ROLLBACK) | `databaze.py` → `vytvor_objednavku()` |
| pohled (VIEW) použitý v aplikaci | `v_objednavka_prehled` → Moje objednávky, detail objednávky |
| parametrizované dotazy, kontrola formulářů na serveru | všude v `app.py` |
| rozpracovaný manuál | `docs/manual.md` |

**Navíc už hotové ze 3. bodu:** administrace na adrese `/admin` (účet `admin@hebka.example` / `admin123`:
produkty, stavy objednávek, statistiky) a 6 automatických testů ve složce `tests/`
(spuštění: `python -m unittest -v`). Vývojové diagramy jsou v `docs/diagramy.md`.

**Zatím není:** UPDATE/DELETE v `dotazy.sql` a zbylé dokumenty (`dokumentace`, `prezentace`, `prehled`).

---

## Složky a soubory

```
Sixta_Martin/
│
├── app.py                  ← HLAVNÍ SOUBOR. Všechny stránky webu (co se stane na které adrese).
├── databaze.py             ← Práce s databází: připojení, dotazy, objednávka v transakci.
├── requirements.txt        ← seznam knihoven, které se instalují (jen Flask)
├── spustit_windows.bat     ← spuštění dvojklikem na Windows
├── spustit_mac.command     ← spuštění dvojklikem na Macu
├── README.md               ← tenhle soubor
├── Issues.txt              ← sem spolužáci zapisují nalezené chyby (peer review)
│   (hebka.db)              ← databáze, vytvoří se sama při 1. spuštění, do gitu nepatří
│
├── templates/              ← HTML STRÁNKY (šablony)
│   ├── zaklad.html         ← společná hlavička, menu, zprávy a patička
│   ├── uvod.html           ← úvodní stránka, jen fotky      → /
│   ├── katalog.html        ← katalog s filtrem              → /katalog
│   ├── produkt.html        ← detail produktu                → /produkt/1, /produkt/2 …
│   ├── kosik.html          ← košík                          → /kosik
│   ├── objednat.html       ← dokončení objednávky           → /objednat
│   ├── objednavka.html     ← detail jedné objednávky        → /objednavka/1 …
│   ├── moje_objednavky.html← seznam mých objednávek         → /moje-objednavky
│   ├── registrace.html     ← registrace                     → /registrace
│   ├── prihlaseni.html     ← přihlášení                     → /prihlaseni
│   ├── doprava.html        ← doprava a platba               → /doprava
│   ├── o_projektu.html     ← autor, technologie, ER diagram → /o-projektu
│   └── chyba.html          ← „stránka nenalezena“
│
├── static/                 ← SOUBORY, KTERÉ SE POSÍLAJÍ BEZE ZMĚNY
│   ├── styl.css            ← jediný CSS soubor = vzhled celého webu (barvy nahoře)
│   ├── er_diagram.svg      ← obrázek ER diagramu
│   ├── datovy_tok.svg      ← obrázek datových toků
│   ├── diagramy/           ← obrázky 3 vývojových diagramů
│   └── obrazky/            ← obrázky produktů (v DB je jen název souboru)
│
├── databaze/               ← SQL SKRIPTY
│   ├── schema.sql          ← CREATE TABLE: 8 tabulek, pohled, indexy (s komentáři)
│   ├── data.sql            ← INSERT: vzorová data
│   ├── dotazy.sql          ← 14 ukázkových SELECT dotazů s vysvětlením
│   └── er_diagram.md       ← ER diagram, vztahy a normalizace (BCNF)
│
└── docs/                   ← DOKUMENTACE
    ├── navrh.md            ← téma, stránky, datové toky, průběh objednávky, plán
    ├── manual.md           ← uživatelský manuál (rozpracovaný)
    └── jak_upravit.md      ← návod na úpravy krok za krokem (i pro začátečníka)
```

## Obrázky produktů

Obrázky ve `static/obrazky/` jsou nakreslené ilustrace obalů (SVG), žádné cizí fotky,
takže nehrozí problém s autorskými právy. Jak je vyměnit za vlastní fotky, je v
**[docs/jak_upravit.md](docs/jak_upravit.md)** (bod 2).

## Chci něco změnit

Přesný návod (přidat produkt, fotku, změnit barvy, přidat stránku …) je v
**[docs/jak_upravit.md](docs/jak_upravit.md)**.
