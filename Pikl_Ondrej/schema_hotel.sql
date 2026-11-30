DROP TABLE IF EXISTS rezervace;
DROP TABLE IF EXISTS host;
DROP TABLE IF EXISTS typ_pokoje;


CREATE TABLE typ_pokoje (
    id            INTEGER PRIMARY KEY,
    nazev         VARCHAR(50) NOT NULL UNIQUE,   -- např. Jednolůžkový
    popis         VARCHAR(200),
    cena_noc      INTEGER NOT NULL,              -- cena za noc v Kč
    pocet_pokoju  INTEGER NOT NULL               -- kolik pokojů tohoto typu hotel má
);


CREATE TABLE host (
    id       INTEGER PRIMARY KEY,
    jmeno    VARCHAR(100) NOT NULL,
    email    VARCHAR(100) NOT NULL UNIQUE,
    telefon  VARCHAR(20)
);


CREATE TABLE rezervace (
    id             INTEGER PRIMARY KEY,
    host_id        INTEGER NOT NULL,
    typ_pokoje_id  INTEGER NOT NULL,
    prijezd        DATE NOT NULL,
    odjezd         DATE NOT NULL,
    cena           INTEGER NOT NULL DEFAULT 0,   -- celková cena v Kč
    FOREIGN KEY (host_id) REFERENCES host(id),
    FOREIGN KEY (typ_pokoje_id) REFERENCES typ_pokoje(id)
);


-- Ukázková data
INSERT INTO typ_pokoje (nazev, popis, cena_noc, pocet_pokoju) VALUES
    ('Jednolůžkový', '1 osoba, snídaně v ceně',    900, 3),
    ('Dvoulůžkový',  '2 osoby, koupelna, TV',     1500, 4),
    ('Apartmá',      '4 osoby, balkon, kuchyňka', 2800, 1);

INSERT INTO host (jmeno, email, telefon) VALUES
    ('Jan Novák', 'jan.novak@example.cz', '+420 777 111 222');

INSERT INTO rezervace (host_id, typ_pokoje_id, prijezd, odjezd, cena) VALUES
    (1, 2, '2026-12-20', '2026-12-23', 4500);
