-- Zničí starou databázi, pokud už existuje
DROP DATABASE IF EXISTS penalty_simulator;

-- Vytvoří novou databázi s podporou kompletní české diakritiky a emotikonů (utf8mb4_czech_ci)
CREATE DATABASE penalty_simulator CHARACTER SET utf8mb4 COLLATE utf8mb4_czech_ci;

-- Přepínač: říká SQL serveru, ať všechny další příkazy (CREATE TABLE) dělá uvnitř této nové databáze
USE penalty_simulator;

-- 1. TABULKA HRÁČŮ (ti, co hru hrají)
CREATE TABLE hraci (
    id         INT NOT NULL AUTO_INCREMENT,                 -- Unikátní ID hráče, databáze si ho čísluje sama automaticky (1, 2, 3...)
    jmeno      VARCHAR(30) NOT NULL UNIQUE,                 -- Uživatelské jméno (max 30 znaků), nesmí chybět a nesmí se opakovat (UNIQUE)
    heslo_hash VARCHAR(255) NOT NULL,                       -- Heslo jako hash (jednosměrně, zpátky se přečíst nedá)
    registrace DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, -- Při insertu se sem automaticky vloží aktuální datum a čas
    PRIMARY KEY (id)                                        -- Říká, že 'id' je hlavním rozpoznávacím znakem každého řádku
);

-- 2. TABULKA TÝMŮ (kluby na výběr ve hře)
CREATE TABLE tymy (
    id      INT NOT NULL AUTO_INCREMENT,                 -- Unikátní ID týmu
    nazev   VARCHAR(50) NOT NULL UNIQUE,                 -- Celý název týmu, nesmí se opakovat
    zkratka CHAR(3) NOT NULL UNIQUE,                     -- Třípísmenná zkratka (např. 'ARS', 'PSG')
    PRIMARY KEY (id)
);

-- 3. TABULKA ZÁPASŮ (evidence toho, že se něco odehrálo)
CREATE TABLE zapasy (
    id       INT NOT NULL AUTO_INCREMENT,
    hrac_id  INT NOT NULL,                                -- Číslo hráče, který zápas spustil
    odehrano DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP, -- Přesný čas odpískání
    PRIMARY KEY (id),
    FOREIGN KEY (hrac_id) REFERENCES hraci (id)           -- Cizí klíč: propojuje zápas s reálným hráčem z tabulky 'hraci' (vztah 1:N)
);

-- 4. SPOJOVACÍ TABULKA (řeší, kdo proti komu vlastně hrál - vztah M:N)
-- Pro jeden zápas sem při ukládání vložíš přesně dva řádky (jeden pro levý tým, druhý pro pravý)
CREATE TABLE zapasy_tymy (
    zapas_id INT NOT NULL,                           -- Odkaz, o který zápas jde
    tym_id   INT NOT NULL,                           -- Odkaz, který tým v něm hrál
    strana   VARCHAR(6) NOT NULL,                    -- 'domaci' (tým hráče) nebo 'hoste' (počítač)
    goly     INT NOT NULL DEFAULT 0,                 -- Počet vstřelených gólů tohoto týmu
    PRIMARY KEY (zapas_id, tym_id),                  -- Složený klíč: jeden tým nemůže hrát ve stejném zápase dvakrát
    FOREIGN KEY (zapas_id) REFERENCES zapasy (id),   -- Propojení na tabulku 'zapasy'
    FOREIGN KEY (tym_id) REFERENCES tymy (id)        -- Propojení na tabulku 'tymy'
);