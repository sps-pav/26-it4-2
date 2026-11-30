-- =====================================================================
--  Hebká – e-shop s pleťovou kosmetikou (skin care)
--  NÁVRH DATABÁZE  (DDL = příkazy, které vytvářejí tabulky)
-- =====================================================================
--  Databáze: SQLite = celá databáze je jeden soubor, nic se neinstaluje.
--  Aplikace si databázi vytvoří sama při prvním spuštění (viz databaze.py).
--
--  Jak skript vyzkoušet ručně (vytvoří soubor hebka.db se všemi tabulkami):
--    - v terminálu:   sqlite3 hebka.db < databaze/schema.sql
--    - nebo v programu "DB Browser for SQLite":
--      New Database → záložka Execute SQL → vložit tento soubor → ▶
--
--  Přehled tabulek (8):
--    uzivatel            zákazníci a administrátoři
--    kategorie           druhy kosmetiky (čištění, hydratace, séra …)
--    produkt             kosmetika, kterou prodáváme
--    produkt_kategorie   který produkt patří do které kategorie   → vztah M:N
--    zpusob_dopravy      Zásilkovna, PPL, osobní odběr
--    stav_objednavky     nová, zaplacená, odeslaná, zrušená
--    objednavka          kdo objednal, kam, kdy a jak
--    polozka_objednavky  co je v objednávce, kolik kusů a za kolik → vztah M:N s vlastními sloupci
--
--  Rozdíly proti MySQL z hodin:
--    INTEGER PRIMARY KEY AUTOINCREMENT  =  INT AUTO_INCREMENT PRIMARY KEY
--    TEXT                               =  VARCHAR(…) nebo DATETIME
--    INTEGER + CHECK (x IN (0, 1))      =  BOOLEAN (0 = ne, 1 = ano)
--
--  Pravidla mazání u cizích klíčů (ON DELETE):
--    RESTRICT = smazat NEJDE, dokud na řádek něco odkazuje
--    CASCADE  = se smazaným řádkem se smažou i řádky, které na něj odkazují
-- =====================================================================

-- SQLite má kontrolu cizích klíčů vypnutou, tímhle ji zapneme.
PRAGMA foreign_keys = ON;

-- Když tabulky už existují, nejdřív je smažeme, aby šel skript spustit znovu.
-- Mažeme v opačném pořadí, než vznikají (nejdřív ty, které odkazují na jiné).
DROP VIEW  IF EXISTS v_objednavka_prehled;
DROP TABLE IF EXISTS polozka_objednavky;
DROP TABLE IF EXISTS objednavka;
DROP TABLE IF EXISTS stav_objednavky;
DROP TABLE IF EXISTS zpusob_dopravy;
DROP TABLE IF EXISTS produkt_kategorie;
DROP TABLE IF EXISTS produkt;
DROP TABLE IF EXISTS kategorie;
DROP TABLE IF EXISTS uzivatel;


-- ---------------------------------------------------------------------
-- 1) UZIVATEL – kdo nakupuje (zákazník) nebo spravuje obchod (admin)
-- ---------------------------------------------------------------------
CREATE TABLE uzivatel (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,   -- číslo uživatele, přidělí se samo
    jmeno        TEXT    NOT NULL,
    prijmeni     TEXT    NOT NULL,
    email        TEXT    NOT NULL UNIQUE,             -- slouží k přihlášení, nesmí být 2× stejný
    heslo_hash   TEXT    NOT NULL,                    -- NE heslo, ale jeho otisk (hash)
    je_admin     INTEGER NOT NULL DEFAULT 0 CHECK (je_admin IN (0, 1)),  -- 0 = zákazník, 1 = admin
    registrovan  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))  -- datum a čas registrace
);


-- ---------------------------------------------------------------------
-- 2) KATEGORIE – druh kosmetiky (Čištění, Hydratace, Séra …)
-- ---------------------------------------------------------------------
CREATE TABLE kategorie (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev  TEXT    NOT NULL UNIQUE,
    popis  TEXT    NOT NULL DEFAULT ''
);


-- ---------------------------------------------------------------------
-- 3) PRODUKT – kosmetický přípravek, který prodáváme
-- ---------------------------------------------------------------------
CREATE TABLE produkt (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev          TEXT    NOT NULL UNIQUE,
    popis          TEXT    NOT NULL DEFAULT '',
    cena_kc        INTEGER NOT NULL CHECK (cena_kc >= 0),           -- cena v celých korunách
    sklad          INTEGER NOT NULL DEFAULT 0 CHECK (sklad >= 0),   -- kolik kusů máme, nikdy pod nulu
    objem_ml       INTEGER NOT NULL CHECK (objem_ml > 0),           -- velikost balení v mililitrech
    hlavni_slozka  TEXT    NOT NULL DEFAULT '',                     -- např. kyselina hyaluronová
    pouziti        TEXT    NOT NULL DEFAULT 'ráno i večer'          -- kdy se přípravek používá
                   CHECK (pouziti IN ('ráno', 'večer', 'ráno i večer')),
    obrazek        TEXT    NOT NULL DEFAULT 'bez_obrazku.svg',      -- název souboru ve složce static/obrazky/
    je_aktivni     INTEGER NOT NULL DEFAULT 1 CHECK (je_aktivni IN (0, 1))  -- 0 = skrytý z nabídky
);


-- ---------------------------------------------------------------------
-- 4) PRODUKT_KATEGORIE – vazební tabulka, vztah M:N
--    Jeden produkt může být ve více kategoriích (opalovací krém je
--    "Ochrana před sluncem" i "Citlivá pleť") a v kategorii je víc produktů.
-- ---------------------------------------------------------------------
CREATE TABLE produkt_kategorie (
    produkt_id    INTEGER NOT NULL,
    kategorie_id  INTEGER NOT NULL,
    PRIMARY KEY (produkt_id, kategorie_id),   -- produkt nemůže být ve stejné kategorii dvakrát
    -- CASCADE: smažu-li produkt nebo kategorii, zařazení ztratí smysl, tak se smaže taky
    FOREIGN KEY (produkt_id)   REFERENCES produkt (id)   ON DELETE CASCADE,
    FOREIGN KEY (kategorie_id) REFERENCES kategorie (id) ON DELETE CASCADE
);


-- ---------------------------------------------------------------------
-- 5) ZPUSOB_DOPRAVY – jak se zboží doručí a kolik to stojí
-- ---------------------------------------------------------------------
CREATE TABLE zpusob_dopravy (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev    TEXT    NOT NULL UNIQUE,
    cena_kc  INTEGER NOT NULL CHECK (cena_kc >= 0)
);


-- ---------------------------------------------------------------------
-- 6) STAV_OBJEDNAVKY – číselník stavů
--    Čísla dáváme ručně: 1 nová, 2 zaplacená, 3 odeslaná, 4 zrušená
-- ---------------------------------------------------------------------
CREATE TABLE stav_objednavky (
    id     INTEGER PRIMARY KEY,
    nazev  TEXT    NOT NULL UNIQUE
);


-- ---------------------------------------------------------------------
-- 7) OBJEDNAVKA – kdo objednal, kam se to posílá, jak a kdy
--    Co je v objednávce, je v tabulce polozka_objednavky.
--    Celková cena se NEUKLÁDÁ, vždy se spočítá z položek (viz pohled níže).
-- ---------------------------------------------------------------------
CREATE TABLE objednavka (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    uzivatel_id      INTEGER NOT NULL,
    stav_id          INTEGER NOT NULL DEFAULT 1,      -- každá objednávka začíná jako 1 = "nová"
    doprava_id       INTEGER NOT NULL,
    cena_dopravy_kc  INTEGER NOT NULL CHECK (cena_dopravy_kc >= 0),  -- cena dopravy V DEN NÁKUPU
    platba           TEXT    NOT NULL CHECK (platba IN ('dobirka', 'prevod')),  -- platba se jen simuluje
    adresa           TEXT    NOT NULL,                -- kam se má balík poslat
    vytvoreno        TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    -- RESTRICT: zákazníka, který už něco objednal, smazat nejde (objednávky jsou doklady)
    FOREIGN KEY (uzivatel_id) REFERENCES uzivatel (id)        ON DELETE RESTRICT,
    -- RESTRICT: stav nebo dopravu, kterou nějaká objednávka používá, smazat nejde
    FOREIGN KEY (stav_id)     REFERENCES stav_objednavky (id) ON DELETE RESTRICT,
    FOREIGN KEY (doprava_id)  REFERENCES zpusob_dopravy (id)  ON DELETE RESTRICT
);


-- ---------------------------------------------------------------------
-- 8) POLOZKA_OBJEDNAVKY – vazební tabulka, vztah M:N s vlastními sloupci
--    V jedné objednávce je víc produktů a jeden produkt je v mnoha objednávkách.
--    Navíc si pamatuje KOLIK kusů a ZA KOLIK se produkt v tu chvíli prodával.
-- ---------------------------------------------------------------------
CREATE TABLE polozka_objednavky (
    objednavka_id   INTEGER NOT NULL,
    produkt_id      INTEGER NOT NULL,
    mnozstvi        INTEGER NOT NULL CHECK (mnozstvi > 0),          -- aspoň 1 kus
    cena_za_kus_kc  INTEGER NOT NULL CHECK (cena_za_kus_kc >= 0),   -- cena V DEN NÁKUPU
    PRIMARY KEY (objednavka_id, produkt_id),   -- stejný produkt je v objednávce jen jednou (víc kusů = mnozstvi)
    -- CASCADE: smažu-li objednávku, její položky bez ní nedávají smysl
    FOREIGN KEY (objednavka_id) REFERENCES objednavka (id) ON DELETE CASCADE,
    -- RESTRICT: prodaný produkt smazat nejde, jinak by ze starých objednávek zmizelo zboží
    --           (místo smazání se produkt skryje: produkt.je_aktivni = 0)
    FOREIGN KEY (produkt_id)    REFERENCES produkt (id)    ON DELETE RESTRICT
);


-- =====================================================================
--  INDEXY – zrychlují hledání podle sloupce (jako rejstřík v knize)
-- =====================================================================

-- Zrychlí stránku "Moje objednávky":
--   SELECT ... FROM objednavka WHERE uzivatel_id = ?
CREATE INDEX idx_objednavka_uzivatel ON objednavka (uzivatel_id);

-- Zrychlí filtr katalogu podle kategorie:
--   SELECT ... FROM produkt_kategorie WHERE kategorie_id = ?
-- Primární klíč této tabulky začíná sloupcem produkt_id, takže hledání
-- jen podle kategorie_id by bez indexu muselo projít celou tabulku.
CREATE INDEX idx_produkt_kategorie_kategorie ON produkt_kategorie (kategorie_id);


-- =====================================================================
--  POHLED (VIEW) – uložený SELECT, ze kterého se čte jako z tabulky
--  Přehled objednávek: jméno zákazníka, stav, doprava a spočítaná cena.
--  Použití:  SELECT * FROM v_objednavka_prehled WHERE uzivatel_id = 1;
--  Web ho používá na stránkách "Moje objednávky" a "Detail objednávky".
-- =====================================================================
CREATE VIEW v_objednavka_prehled AS
SELECT
    o.id                                               AS objednavka_id,
    o.uzivatel_id,
    u.jmeno || ' ' || u.prijmeni                       AS zakaznik,
    u.email,
    o.stav_id,
    s.nazev                                            AS stav,
    d.nazev                                            AS doprava,
    o.platba,
    o.adresa,
    o.vytvoreno,
    COALESCE(SUM(p.mnozstvi), 0)                       AS pocet_kusu,
    COALESCE(SUM(p.mnozstvi * p.cena_za_kus_kc), 0)    AS cena_zbozi_kc,
    o.cena_dopravy_kc,
    COALESCE(SUM(p.mnozstvi * p.cena_za_kus_kc), 0)
        + o.cena_dopravy_kc                            AS celkem_kc
FROM objednavka o
JOIN uzivatel        u ON u.id = o.uzivatel_id
JOIN stav_objednavky s ON s.id = o.stav_id
JOIN zpusob_dopravy  d ON d.id = o.doprava_id
LEFT JOIN polozka_objednavky p ON p.objednavka_id = o.id   -- LEFT: ukáže i objednávku bez položek
GROUP BY o.id;
