Dokumentace

1. Úvod
Školní projekt slouží k nákupu kopaček, obsahuje vyhledávání a různé filtry. Také se můžete přihlásit jako admin a uživatel. Jednoduchý styl a nic zbytečného.

2. Technologie
Stránka je psána v Pythonu. Také se používá technologie Flask. Najdete tam i SQLite, CSS a HTML.

3. Struktura
BOOTIQ/
├── app.py                 celý backend bez databáze
├── db_app.py              databáze backend
├── db_config.py           cesta k databázi
├── requirements.txt       Flask
├── README.md              rychlý návod
├── databaze/
│   ├── schema.sql         tabulky, omezení, index, pohled
│   ├── data.sql           ukázková data
│   └── dotazy.sql         ukázky pokročilých SQL dotazů
├── templates/             HTML šablony 
├── static/
│   ├── style.css          jediný CSS soubor
│   ├── images/            obrázky kopaček (kopacky-<ID>.svg / .jpg)
│   └── diagrams/          ER diagram a 3 vývojové diagramy (PNG)
└── docs/                  dokumentace, manuál, prezentace, přehled

4. Spuštění
py -m venv .venv - vytvoření virtuálního prostředí
.venv\Scripts\activate - spustíme virtuální prostředí
py -m pip install -r requirements.txt - řekneme, že se to musí načíst pomocí Flask
py app.py - spustíme web
klikneme na IP adresu

Demo účty (heslo demo1234): zakaznik@demo.cz, admin@demo.cz.

5. Funkce

Zákazník: katalog z databáze (hledání přes LIKE, filtr podle povrchu, značky, velikosti nohy
a ceny, řazení podle názvu a ceny), detail s dostupností na skladě, registrace a přihlášení,
košík (přidat, změnit množství, odebrat, celková cena), objednávka s kontrolou skladu
a simulovanou platbou a dopravou, historie vlastních objednávek (zrušit jde jen nová).

Administrátor: přidání, úprava a skrytí produktu, změna stavu objednávek
(nová → zaplacená → odeslaná / zrušená), statistiky (tržby podle kategorie, nejprodávanější
produkty, počet a průměrná hodnota objednávek, produkty dražší než průměr).