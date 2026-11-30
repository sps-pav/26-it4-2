-- DATABÁZE PRO HRU HAD
-- Ukládá hráče a výsledky jejich her (skóre).
--
-- Tabulky:
--   hrac  - kdo hraje (jméno)
--   hra   - jedna odehraná hra: kdo ji hrál, kolik měl skóre a kdy
--
-- Vztah: jeden hráč může mít MNOHO her (1 : N)

-- Smažeme staré tabulky, pokud už existují (aby šel soubor spustit znovu)
DROP TABLE IF EXISTS hra;
DROP TABLE IF EXISTS hrac;

-- ---------- Tabulka HRÁČŮ ----------
CREATE TABLE hrac (
    id     INTEGER PRIMARY KEY,          -- jedinečné číslo hráče
    jmeno  VARCHAR(50) NOT NULL UNIQUE   -- jméno hráče (nesmí se opakovat)
);

-- ---------- Tabulka HER ----------
CREATE TABLE hra (
    id       INTEGER PRIMARY KEY,                 -- jedinečné číslo hry
    hrac_id  INTEGER NOT NULL,                    -- kdo hru hrál
    skore    INTEGER NOT NULL DEFAULT 0,          -- kolik jídel had snědl
    datum    DATETIME DEFAULT CURRENT_TIMESTAMP,  -- kdy se hrálo
    FOREIGN KEY (hrac_id) REFERENCES hrac(id)     -- odkaz na tabulku hrac
);

-- ---------- Ukázková data ----------
INSERT INTO hrac (id, jmeno) VALUES (1, 'Pepa');
INSERT INTO hrac (id, jmeno) VALUES (2, 'Jana');

INSERT INTO hra (hrac_id, skore) VALUES (1, 5);
INSERT INTO hra (hrac_id, skore) VALUES (1, 12);
INSERT INTO hra (hrac_id, skore) VALUES (2, 8);

-- ---------- Ukázkový dotaz: TOP 10 nejlepších výsledků ----------
-- SELECT hrac.jmeno, hra.skore, hra.datum
-- FROM hra
-- JOIN hrac ON hra.hrac_id = hrac.id
-- ORDER BY hra.skore DESC
-- LIMIT 10;
