PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS role (
    id_role INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev   TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS uzivatel (
    id_uzivatel      INTEGER PRIMARY KEY AUTOINCREMENT,
    jmeno            TEXT NOT NULL,
    email            TEXT NOT NULL UNIQUE,
    heslo_hash       TEXT NOT NULL,
    id_role          INTEGER NOT NULL DEFAULT 1,
    datum_registrace TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_role) REFERENCES role(id_role) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS kategorie (
    id_kategorie INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev        TEXT NOT NULL UNIQUE,
    popis        TEXT
);

CREATE TABLE IF NOT EXISTS produkt (
    id_produkt  INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev       TEXT NOT NULL,
    popis       TEXT,
    cena        REAL NOT NULL CHECK (cena >= 0),
    sklad       INTEGER NOT NULL DEFAULT 0 CHECK (sklad >= 0),
    svetlo      TEXT,
    zalivka     TEXT,
    teplota     TEXT,
    obrazek     TEXT,
    viditelny   INTEGER NOT NULL DEFAULT 1,
    doporuceny  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS produkt_kategorie (
    id_produkt   INTEGER NOT NULL,
    id_kategorie INTEGER NOT NULL,
    PRIMARY KEY (id_produkt, id_kategorie),
    FOREIGN KEY (id_produkt)   REFERENCES produkt(id_produkt)     ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (id_kategorie) REFERENCES kategorie(id_kategorie) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS stav_objednavky (
    id_stav INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev   TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS zpusob_platby (
    id_platba INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev     TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS objednavka (
    id_objednavka   INTEGER PRIMARY KEY AUTOINCREMENT,
    id_uzivatel     INTEGER NULL,
    id_stav         INTEGER NOT NULL DEFAULT 1,
    id_platba       INTEGER NOT NULL,
    datum_vytvoreni TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    jmeno_prijemce  TEXT NOT NULL,
    email_prijemce  TEXT NOT NULL,
    adresa          TEXT NOT NULL,
    mesto           TEXT NOT NULL,
    psc             TEXT NOT NULL,
    FOREIGN KEY (id_uzivatel) REFERENCES uzivatel(id_uzivatel)     ON DELETE SET NULL ON UPDATE CASCADE,
    FOREIGN KEY (id_stav)     REFERENCES stav_objednavky(id_stav)  ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (id_platba)   REFERENCES zpusob_platby(id_platba) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS polozka_objednavky (
    id_objednavka INTEGER NOT NULL,
    id_produkt    INTEGER NOT NULL,
    mnozstvi      INTEGER NOT NULL CHECK (mnozstvi > 0),
    cena_za_kus   REAL NOT NULL CHECK (cena_za_kus >= 0),
    PRIMARY KEY (id_objednavka, id_produkt),
    FOREIGN KEY (id_objednavka) REFERENCES objednavka(id_objednavka) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (id_produkt)    REFERENCES produkt(id_produkt)       ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS kosik_polozka (
    id_uzivatel INTEGER NOT NULL,
    id_produkt  INTEGER NOT NULL,
    mnozstvi    INTEGER NOT NULL DEFAULT 1 CHECK (mnozstvi > 0),
    PRIMARY KEY (id_uzivatel, id_produkt),
    FOREIGN KEY (id_uzivatel) REFERENCES uzivatel(id_uzivatel) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (id_produkt)  REFERENCES produkt(id_produkt)   ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS kontaktni_zprava (
    id_zprava   INTEGER PRIMARY KEY AUTOINCREMENT,
    id_uzivatel INTEGER NULL,
    jmeno       TEXT NOT NULL,
    email       TEXT NOT NULL,
    zprava      TEXT NOT NULL,
    datum       TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_uzivatel) REFERENCES uzivatel(id_uzivatel) ON DELETE SET NULL ON UPDATE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_produkt_nazev ON produkt(nazev);
