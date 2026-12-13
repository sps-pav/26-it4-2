INSERT OR IGNORE INTO role (id_role, nazev) VALUES
    (1, 'zakaznik'),
    (2, 'administrator'),
    (3, 'skladnik');

INSERT OR IGNORE INTO uzivatel (id_uzivatel, jmeno, email, heslo_hash, id_role) VALUES
    (1, 'Admin Listnatec', 'admin@listnatec.cz', 'pbkdf2:sha256:600000$demo$hash_admin', 2),
    (2, 'Jana Nováková',   'jana@email.cz',      'pbkdf2:sha256:600000$demo$hash_jana',  1),
    (3, 'Petr Svoboda',    'petr@email.cz',      'pbkdf2:sha256:600000$demo$hash_petr',  1);

INSERT OR IGNORE INTO kategorie (id_kategorie, nazev, popis) VALUES
    (1, 'Listové rostliny',    'Rostliny pěstované kvůli dekorativním listům'),
    (2, 'Sukulenty a kaktusy', 'Nenáročné rostliny, které zadržují vodu'),
    (3, 'Palmy',               'Větší rostliny do světlých místností'),
    (4, 'Kvetoucí rostliny',   'Rostliny s okrasnými květy');

INSERT OR IGNORE INTO produkt (id_produkt, nazev, popis, cena, sklad, svetlo, zalivka, teplota, obrazek, viditelny, doporuceny) VALUES
    (1, 'Monstera',    'Velké listy s dírami, oblíbená i u začátečníků.', 399.00, 15, 'Hodně světla, ne přímé slunce', 'Když je půda nahoře suchá', '18-25 °C', 'monstera.jpg',    1, 1),
    (2, 'Kaktus',      'Nenáročná rostlina, zalévá se málo.',            129.00, 40, 'Plné slunce',                  'Jednou za 2-3 týdny',       '15-30 °C', 'kaktus.jpg',      1, 1),
    (3, 'Zamioculcas', 'Přežije i velmi málo světla.',                   349.00, 10, 'I stín',                       'Zřídka',                    '16-28 °C', 'zamioculcas.jpg', 1, 1),
    (4, 'Pilea',       'Malá rostlina s kulatými lístky.',               179.00, 25, 'Světlé místo',                 'Mírně vlhká půda',          '18-24 °C', 'pilea.jpg',       1, 0),
    (5, 'Areka',       'Palma, která potřebuje hodně světla.',           459.00,  5, 'Hodně světla',                 'Pravidelně',                '18-26 °C', 'areka.jpg',       1, 0),
    (6, 'Orchidej',    'Dlouho kvete, nutná opatrná zálivka.',           299.00, 12, 'Světlo bez přímého slunce',    'Ponořením jednou týdně',    '18-25 °C', 'orchidej.jpg',    1, 0);

INSERT OR IGNORE INTO produkt_kategorie (id_produkt, id_kategorie) VALUES
    (1, 1), (2, 2), (3, 1), (3, 2), (4, 1), (5, 3), (6, 4);

INSERT OR IGNORE INTO stav_objednavky (id_stav, nazev) VALUES
    (1, 'nová'), (2, 'zaplacená'), (3, 'odeslaná'), (4, 'zrušená');

INSERT OR IGNORE INTO zpusob_platby (id_platba, nazev) VALUES
    (1, 'dobírka'), (2, 'převodem'), (3, 'hotově při převzetí');

INSERT OR IGNORE INTO objednavka (id_objednavka, id_uzivatel, id_stav, id_platba, datum_vytvoreni, jmeno_prijemce, email_prijemce, adresa, mesto, psc) VALUES
    (1, 2,    3, 1, '2026-10-05 14:20:00', 'Jana Nováková', 'jana@email.cz',  'Ukázková 1', 'Ostrava',  '70000'),
    (2, 3,    2, 2, '2026-10-12 09:10:00', 'Petr Svoboda',  'petr@email.cz',  'Lipová 22',  'Studénka', '74213'),
    (3, NULL, 1, 1, '2026-11-02 18:45:00', 'Karel Dvořák',  'karel@email.cz', 'Polní 8',    'Kladno',   '27201');

INSERT OR IGNORE INTO polozka_objednavky (id_objednavka, id_produkt, mnozstvi, cena_za_kus) VALUES
    (1, 1, 1, 399.00),
    (1, 2, 2, 129.00),
    (2, 3, 1, 349.00),
    (3, 6, 1, 299.00),
    (3, 4, 1, 179.00);

INSERT OR IGNORE INTO kosik_polozka (id_uzivatel, id_produkt, mnozstvi) VALUES
    (2, 3, 1), (3, 1, 2), (3, 5, 1);

INSERT OR IGNORE INTO kontaktni_zprava (id_zprava, id_uzivatel, jmeno, email, zprava) VALUES
    (1, 2,    'Jana Nováková', 'jana@email.cz',  'Dobrý den, kdy bude skladem Areka?'),
    (2, NULL, 'Karel Dvořák',  'karel@email.cz', 'Posíláte i na Slovensko?'),
    (3, 3,    'Petr Svoboda',  'petr@email.cz',  'Děkuji za rychlé doručení.');
