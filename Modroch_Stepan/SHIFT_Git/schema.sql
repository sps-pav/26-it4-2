
-- SHIFT – databázové schéma pro SQLite

PRAGMA foreign_keys = ON;

-- 1. AUTOMOBILKY
CREATE TABLE IF NOT EXISTS automobilky (
    automobilka_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev TEXT NOT NULL UNIQUE
);

-- 2. MODELY AUTOMOBILŮ
CREATE TABLE IF NOT EXISTS modely_automobilu (
    model_id INTEGER PRIMARY KEY AUTOINCREMENT,
    automobilka_id INTEGER NOT NULL,
    nazev TEXT NOT NULL,

    FOREIGN KEY (automobilka_id)
        REFERENCES automobilky(automobilka_id),

    UNIQUE (automobilka_id, nazev)
);

-- 3. GENERACE AUTOMOBILŮ
CREATE TABLE IF NOT EXISTS generace_automobilu (
    generace_id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_id INTEGER NOT NULL,
    oznaceni TEXT NOT NULL,
    rok_od INTEGER,
    rok_do INTEGER,
    poznamka TEXT,

    FOREIGN KEY (model_id)
        REFERENCES modely_automobilu(model_id),

    UNIQUE (model_id, oznaceni)
);

-- 4. VÝROBCI VÝFUKŮ
CREATE TABLE IF NOT EXISTS vyrobci (
    vyrobce_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev TEXT NOT NULL UNIQUE,
    web TEXT
);

-- 5. TYPY VÝFUKŮ
CREATE TABLE IF NOT EXISTS typy_vyfuku (
    typ_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nazev TEXT NOT NULL UNIQUE
);

-- 6. PRODUKTY
CREATE TABLE IF NOT EXISTS produkty (
    produkt_id INTEGER PRIMARY KEY AUTOINCREMENT,
    vyrobce_id INTEGER NOT NULL,
    typ_id INTEGER NOT NULL,
    nazev TEXT NOT NULL,
    kod_produktu TEXT UNIQUE,
    cena_kc REAL NOT NULL,
    popis TEXT,
    url_vyrobce TEXT,
    aktivni INTEGER NOT NULL DEFAULT 1
        CHECK (aktivni IN (0, 1)),
    datum_vytvoreni TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (vyrobce_id)
        REFERENCES vyrobci(vyrobce_id),

    FOREIGN KEY (typ_id)
        REFERENCES typy_vyfuku(typ_id),

    CHECK (cena_kc >= 0)
);

-- 7. PARAMETRY PRODUKTŮ
CREATE TABLE IF NOT EXISTS parametry_produktu (
    parametr_id INTEGER PRIMARY KEY AUTOINCREMENT,
    produkt_id INTEGER NOT NULL,
    nazev TEXT NOT NULL,
    hodnota TEXT NOT NULL,
    poradi INTEGER NOT NULL DEFAULT 0,

    FOREIGN KEY (produkt_id)
        REFERENCES produkty(produkt_id)
        ON DELETE CASCADE,

    UNIQUE (produkt_id, nazev)
);

-- 8. OBRÁZKY PRODUKTŮ
CREATE TABLE IF NOT EXISTS obrazky_produktu (
    obrazek_id INTEGER PRIMARY KEY AUTOINCREMENT,
    produkt_id INTEGER NOT NULL,
    cesta TEXT NOT NULL,
    alternativni_text TEXT,
    hlavni INTEGER NOT NULL DEFAULT 0
        CHECK (hlavni IN (0, 1)),
    poradi INTEGER NOT NULL DEFAULT 0,

    FOREIGN KEY (produkt_id)
        REFERENCES produkty(produkt_id)
        ON DELETE CASCADE
);

-- 9. KOMPATIBILITA PRODUKTŮ S AUTOMOBILY
CREATE TABLE IF NOT EXISTS produkt_kompatibility (
    kompatibilita_id INTEGER PRIMARY KEY AUTOINCREMENT,
    produkt_id INTEGER NOT NULL,
    generace_id INTEGER NOT NULL,
    rok_od INTEGER,
    rok_do INTEGER,
    poznamka TEXT,
    stav_overeni TEXT NOT NULL DEFAULT 'neovereno'
        CHECK (stav_overeni IN ('neovereno', 'overeno')),

    FOREIGN KEY (produkt_id)
        REFERENCES produkty(produkt_id)
        ON DELETE CASCADE,

    FOREIGN KEY (generace_id)
        REFERENCES generace_automobilu(generace_id),

    UNIQUE (produkt_id, generace_id, rok_od, rok_do)
);

-- INDEXY PRO RYCHLEJŠÍ VYHLEDÁVÁNÍ
CREATE INDEX IF NOT EXISTS idx_modely_automobilka
ON modely_automobilu(automobilka_id);

CREATE INDEX IF NOT EXISTS idx_generace_model
ON generace_automobilu(model_id);

CREATE INDEX IF NOT EXISTS idx_produkty_vyrobce
ON produkty(vyrobce_id);

CREATE INDEX IF NOT EXISTS idx_produkty_typ
ON produkty(typ_id);

CREATE INDEX IF NOT EXISTS idx_kompatibilita_produkt
ON produkt_kompatibility(produkt_id);

CREATE INDEX IF NOT EXISTS idx_kompatibilita_generace
ON produkt_kompatibility(generace_id);
