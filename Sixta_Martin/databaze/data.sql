-- =====================================================================
--  Hebká – VZOROVÁ DATA  (DML = příkazy, které vkládají řádky)
-- =====================================================================
--  Spouští se až PO schema.sql. Aplikace to při prvním spuštění udělá
--  sama (viz databaze.py). Ručně:
--     sqlite3 hebka.db < databaze/schema.sql
--     sqlite3 hebka.db < databaze/data.sql
--
--  Účty na vyzkoušení:
--     jan.novak@example.com     heslo123   zákazník
--     eva.mala@example.com      heslo123   zákazník
--     petr.dvorak@example.com   heslo123   zákazník
--     admin@hebka.example       admin123   administrátor
--
--  Hesla jsou uložená jako hash (otisk). Všichni tři zákazníci mají stejné
--  heslo, a přesto jsou otisky různé: každý má jinou "sůl" (náhodný text
--  mezi znaky $ … $), takže ze stejných otisků nepoznáš stejná hesla.
-- =====================================================================

PRAGMA foreign_keys = ON;


-- ---------- UŽIVATELÉ ----------
INSERT INTO uzivatel (id, jmeno, prijmeni, email, heslo_hash, je_admin, registrovan) VALUES
    (1, 'Jan',   'Novák',  'jan.novak@example.com',
        'pbkdf2:sha256:1000000$TQiQJEEIoPM1w56h$624616a2e7efedf8b2f014fa95df3d2460abc694340f7f93c33aa112384fcf2b',
        0, '2026-09-15 18:20:00'),
    (2, 'Eva',   'Malá',   'eva.mala@example.com',
        'pbkdf2:sha256:1000000$Ft5cLXyecFXsfULN$d9e8b022209afe1616c3f986814b650a54180d89adf30943d6190ebc529e91b3',
        0, '2026-10-02 09:05:00'),
    (3, 'Petr',  'Dvořák', 'petr.dvorak@example.com',
        'pbkdf2:sha256:1000000$2ZPqGxtv5MoslWvE$b1f355a63949c0a77c7e114d9f5c8825e5ecaf5e9a62f7c924d3d80f9c2693dc',
        0, '2026-10-20 21:45:00'),
    (4, 'Admin', 'Hebká',  'admin@hebka.example',
        'pbkdf2:sha256:1000000$b3pHxCeCwhn0L2l9$f28104e36e2a551379e87e49e7f753d472e2445d0443be3d23c2f6ae8ba6d657',
        1, '2026-09-01 08:00:00');


-- ---------- KATEGORIE ----------
INSERT INTO kategorie (id, nazev, popis) VALUES
    (1, 'Čištění',              'Gely a micelární vody na mytí a odlíčení pleti.'),
    (2, 'Hydratace',            'Krémy, které pleti dodají vodu a zjemní ji.'),
    (3, 'Séra',                 'Silné přípravky na konkrétní potíže pleti.'),
    (4, 'Ochrana před sluncem', 'Krémy s SPF proti spálení a stárnutí pleti.'),
    (5, 'Masky',                'Péče na 10 minut jednou až dvakrát týdně.'),
    (6, 'Oči a rty',            'Jemná péče pro nejcitlivější místa.'),
    (7, 'Citlivá pleť',         'Bez parfemace, vhodné i pro podrážděnou pleť.');


-- ---------- PRODUKTY ----------
-- Jílová maska má sklad 0 → v katalogu je "vyprodáno".
-- Tonikum má je_aktivni = 0 → je skryté, v katalogu se vůbec neukáže.
-- Sloupec obrazek = název souboru ve složce static/obrazky/
INSERT INTO produkt (id, nazev, popis, cena_kc, sklad, objem_ml, hlavni_slozka, pouziti, obrazek, je_aktivni) VALUES
    (1,  'Jemný čisticí gel',
         'Jemně umyje pleť a nevysušuje ji. Vhodný na každodenní použití.',
         249, 14, 200, 'aloe vera',            'ráno i večer', 'cistici_gel.svg',      1),
    (2,  'Micelární voda',
         'Odlíčí make-up i nečistoty, není potřeba oplachovat.',
         189, 25, 400, 'micely a panthenol',   'ráno i večer', 'micelarni_voda.svg',   1),
    (3,  'Hydratační krém s kyselinou hyaluronovou',
         'Lehký denní krém, rychle se vstřebá a hydratuje pleť celý den.',
         399, 10,  50, 'kyselina hyaluronová', 'ráno',         'hydratacni_krem.svg',  1),
    (4,  'Noční regenerační krém',
         'Bohatší krém na noc, obnovuje ochrannou vrstvu pleti.',
         449,  6,  50, 'ceramidy',             'večer',        'nocni_krem.svg',       1),
    (5,  'Sérum s vitaminem C',
         'Rozjasní unavenou pleť a sjednotí její tón.',
         529,  8,  30, 'vitamin C',            'ráno',         'serum_vitamin_c.svg',  1),
    (6,  'Sérum s niacinamidem',
         'Zmenšuje viditelnost pórů a zklidňuje mastnou pleť.',
         349, 12,  30, 'niacinamid 10 %',      'ráno i večer', 'serum_niacinamid.svg', 1),
    (7,  'Opalovací krém SPF 50',
         'Vysoká ochrana před sluncem, nezanechává bílé stopy.',
         379,  9,  50, 'minerální UV filtry',  'ráno',         'opalovaci_krem.svg',   1),
    (8,  'Jílová pleťová maska',
         'Vyčistí póry a zmatní pleť. Stačí 10 minut jednou týdně.',
         299,  0,  75, 'zelený jíl',           'večer',        'jilova_maska.svg',     1),
    (9,  'Krém na oční okolí',
         'Zmírní otoky a tmavé kruhy pod očima.',
         459,  4,  15, 'kofein',               'ráno i večer', 'ocni_krem.svg',        1),
    (10, 'Balzám na rty',
         'Vyživí a ochrání suché a popraskané rty.',
         119, 30,   5, 'bambucké máslo',       'ráno i večer', 'balzam_na_rty.svg',    1),
    (11, 'Pleťové tonikum (staré balení)',
         'Už se neprodává, proto je skryté.',
         159,  0, 200, 'růžová voda',          'ráno i večer', 'bez_obrazku.svg',      0);


-- ---------- ZAŘAZENÍ PRODUKTŮ DO KATEGORIÍ (vztah M:N) ----------
-- (číslo produktu, číslo kategorie)
INSERT INTO produkt_kategorie (produkt_id, kategorie_id) VALUES
    (1, 1), (1, 7),     -- čisticí gel: Čištění, Citlivá pleť
    (2, 1), (2, 7),     -- micelární voda: Čištění, Citlivá pleť
    (3, 2),             -- hydratační krém: Hydratace
    (4, 2), (4, 7),     -- noční krém: Hydratace, Citlivá pleť
    (5, 3),             -- sérum vitamin C: Séra
    (6, 3),             -- sérum niacinamid: Séra
    (7, 4), (7, 7),     -- opalovací krém: Ochrana před sluncem, Citlivá pleť
    (8, 5),             -- jílová maska: Masky
    (9, 6), (9, 2),     -- oční krém: Oči a rty, Hydratace
    (10, 6),            -- balzám na rty: Oči a rty
    (11, 1);            -- tonikum: Čištění


-- ---------- ZPŮSOBY DOPRAVY ----------
INSERT INTO zpusob_dopravy (id, nazev, cena_kc) VALUES
    (1, 'Zásilkovna',               79),
    (2, 'PPL na adresu',           119),
    (3, 'Osobní odběr na prodejně',  0);


-- ---------- STAVY OBJEDNÁVKY (čísla jsou pevná, aplikace s nimi počítá) ----------
INSERT INTO stav_objednavky (id, nazev) VALUES
    (1, 'nová'),
    (2, 'zaplacená'),
    (3, 'odeslaná'),
    (4, 'zrušená');


-- ---------- OBJEDNÁVKY ----------
INSERT INTO objednavka (id, uzivatel_id, stav_id, doprava_id, cena_dopravy_kc, platba, adresa, vytvoreno) VALUES
    (1, 1, 3, 1,  69, 'prevod',  'Jan Novák, Hlavní 12, 272 01 Kladno',     '2026-10-03 17:12:00'),
    (2, 2, 2, 2, 119, 'prevod',  'Eva Malá, Školní 5, 160 00 Praha 6',      '2026-10-25 10:40:00'),
    (3, 1, 1, 3,   0, 'dobirka', 'Jan Novák, Hlavní 12, 272 01 Kladno',     '2026-11-10 19:03:00'),
    (4, 3, 4, 1,  79, 'dobirka', 'Petr Dvořák, Nádražní 8, 273 51 Unhošť',  '2026-11-18 08:30:00');


-- ---------- POLOŽKY OBJEDNÁVEK (vztah M:N s vlastními sloupci) ----------
-- (objednávka, produkt, počet kusů, cena za kus V DEN NÁKUPU)
-- Všimni si objednávky 1: hydratační krém se tehdy prodával za 379 Kč,
-- dnes stojí 399 Kč. Stará objednávka si pořád pamatuje 379 Kč.
-- Stejně tak doprava (Zásilkovna tehdy stála 69 Kč, dnes 79 Kč).
INSERT INTO polozka_objednavky (objednavka_id, produkt_id, mnozstvi, cena_za_kus_kc) VALUES
    (1, 3, 1, 379),
    (1, 10, 2, 119),
    (2, 5, 1, 529),
    (2, 7, 1, 379),
    (3, 2, 1, 189),
    (3, 6, 1, 349),
    (4, 4, 1, 449);
