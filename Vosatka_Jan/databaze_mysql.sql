-- ============================================================
--  DATABÁZE PRO AUTOBAZAR VOZOVNA – verze pro MySQL / MariaDB
--  (pro SQLite je soubor databaze.sql)
-- ============================================================

-- Vytvoří databázi s češtinou (utf8mb4) a přepne se do ní.
-- Pokud ti váš nástroj vytváření databází nedovolí, smaž tyto 2 řádky
-- a vyber si databázi ručně.
CREATE DATABASE IF NOT EXISTS autobazar CHARACTER SET utf8mb4 COLLATE utf8mb4_czech_ci;
USE autobazar;

-- ---------- Číselníky (hodnoty, které se opakují) ----------
CREATE TABLE kategorie (
  id    INT PRIMARY KEY AUTO_INCREMENT,
  kod   VARCHAR(50)  NOT NULL UNIQUE,   -- např. 'luxusni' (používá se v kódu stránky)
  nazev VARCHAR(100) NOT NULL           -- např. 'Luxusní' (vidí návštěvník)
);

CREATE TABLE znacky (
  id    INT PRIMARY KEY AUTO_INCREMENT,
  nazev VARCHAR(100) NOT NULL UNIQUE    -- např. 'Škoda'
);

CREATE TABLE vybava (
  id    INT PRIMARY KEY AUTO_INCREMENT,
  nazev VARCHAR(150) NOT NULL UNIQUE    -- např. 'Tažné zařízení'
);

-- ---------- Hlavní tabulka: auta ----------
CREATE TABLE auta (
  id           INT PRIMARY KEY AUTO_INCREMENT,
  nazev        VARCHAR(150) NOT NULL,                       -- 'Škoda Octavia 2.0 TDI'
  znacka_id    INT NOT NULL,
  kategorie_id INT NOT NULL,
  palivo       VARCHAR(20) NOT NULL,
  prevodovka   VARCHAR(20) NOT NULL,
  rok          INT NOT NULL,
  najezd_km    INT NOT NULL,
  cena         INT NOT NULL,                                -- v Kč
  barva        VARCHAR(10) NOT NULL,                        -- např. '#2f5d8a'
  dostupne     TINYINT(1) NOT NULL DEFAULT 1,               -- 1 = na prodej, 0 = prodáno
  CONSTRAINT chk_palivo     CHECK (palivo IN ('Nafta','Benzín','Hybrid','Elektro')),
  CONSTRAINT chk_prevodovka CHECK (prevodovka IN ('Manuál','Automat')),
  CONSTRAINT chk_rok        CHECK (rok BETWEEN 1990 AND 2100),
  CONSTRAINT chk_najezd     CHECK (najezd_km >= 0),
  CONSTRAINT chk_cena       CHECK (cena > 0),
  -- cizí klíče: auto musí odkazovat na existující značku a kategorii
  CONSTRAINT fk_auta_znacka    FOREIGN KEY (znacka_id)    REFERENCES znacky(id),
  CONSTRAINT fk_auta_kategorie FOREIGN KEY (kategorie_id) REFERENCES kategorie(id)
);

-- ---------- Vazba M:N – auto má víc výbav, výbava je u víc aut ----------
CREATE TABLE auta_vybava (
  auto_id   INT NOT NULL,
  vybava_id INT NOT NULL,
  PRIMARY KEY (auto_id, vybava_id),                          -- stejná dvojice nesmí být dvakrát
  CONSTRAINT fk_av_auto   FOREIGN KEY (auto_id)   REFERENCES auta(id)   ON DELETE CASCADE,
  CONSTRAINT fk_av_vybava FOREIGN KEY (vybava_id) REFERENCES vybava(id) ON DELETE CASCADE
);

-- ---------- Fotky aut (jedno auto = víc fotek) ----------
CREATE TABLE fotky (
  id      INT PRIMARY KEY AUTO_INCREMENT,
  auto_id INT NOT NULL,
  soubor  VARCHAR(255) NOT NULL,                             -- např. 'fotky/bmw-530d-1.jpg'
  poradi  INT NOT NULL DEFAULT 1,                            -- pořadí fotky (1 = hlavní)
  CONSTRAINT fk_fotky_auto FOREIGN KEY (auto_id) REFERENCES auta(id) ON DELETE CASCADE
);

-- ---------- Poptávky z kontaktního formuláře ----------
CREATE TABLE poptavky (
  id        INT PRIMARY KEY AUTO_INCREMENT,
  auto_id   INT NULL,                                        -- může být prázdné (obecný dotaz)
  jmeno     VARCHAR(100) NOT NULL,
  telefon   VARCHAR(30)  NOT NULL,
  zprava    TEXT,
  vytvoreno DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_poptavky_auto FOREIGN KEY (auto_id) REFERENCES auta(id) ON DELETE SET NULL
);

-- ---------- Indexy (zrychlí hledání a filtrování) ----------
CREATE INDEX idx_auta_kategorie ON auta(kategorie_id);
CREATE INDEX idx_auta_znacka    ON auta(znacka_id);
CREATE INDEX idx_auta_cena      ON auta(cena);

-- ---------- Pohled: auta s přeloženými názvy (to, co potřebuje web) ----------
CREATE VIEW v_auta AS
SELECT a.id, a.nazev, z.nazev AS znacka, k.nazev AS kategorie,
       a.palivo, a.prevodovka, a.rok, a.najezd_km, a.cena, a.barva
FROM auta a
JOIN znacky z    ON z.id = a.znacka_id
JOIN kategorie k ON k.id = a.kategorie_id
WHERE a.dostupne = 1;

-- ============================================================
--  DATA
-- ============================================================

INSERT INTO kategorie (id, kod, nazev) VALUES (1, 'luxusni', 'Luxusní');
INSERT INTO kategorie (id, kod, nazev) VALUES (2, 'osobni', 'Osobní');
INSERT INTO kategorie (id, kod, nazev) VALUES (3, 'suv', 'SUV');
INSERT INTO kategorie (id, kod, nazev) VALUES (4, 'dodavky', 'Dodávky');
INSERT INTO kategorie (id, kod, nazev) VALUES (5, 'sportovni', 'Sportovní');
INSERT INTO kategorie (id, kod, nazev) VALUES (6, 'pickupy', 'Pick-upy');

INSERT INTO znacky (id, nazev) VALUES (1, 'BMW');
INSERT INTO znacky (id, nazev) VALUES (2, 'Mercedes-Benz');
INSERT INTO znacky (id, nazev) VALUES (3, 'Audi');
INSERT INTO znacky (id, nazev) VALUES (4, 'Porsche');
INSERT INTO znacky (id, nazev) VALUES (5, 'Lexus');
INSERT INTO znacky (id, nazev) VALUES (6, 'Škoda');
INSERT INTO znacky (id, nazev) VALUES (7, 'Volkswagen');
INSERT INTO znacky (id, nazev) VALUES (8, 'Toyota');
INSERT INTO znacky (id, nazev) VALUES (9, 'Hyundai');
INSERT INTO znacky (id, nazev) VALUES (10, 'Citroën');
INSERT INTO znacky (id, nazev) VALUES (11, 'Renault');
INSERT INTO znacky (id, nazev) VALUES (12, 'Ford');
INSERT INTO znacky (id, nazev) VALUES (13, 'Mazda');
INSERT INTO znacky (id, nazev) VALUES (14, 'Mitsubishi');
INSERT INTO znacky (id, nazev) VALUES (15, 'Isuzu');

INSERT INTO vybava (id, nazev) VALUES (1, 'Kožené sedačky s vyhříváním');
INSERT INTO vybava (id, nazev) VALUES (2, 'Adaptivní tempomat');
INSERT INTO vybava (id, nazev) VALUES (3, 'Panoramatické střešní okno');
INSERT INTO vybava (id, nazev) VALUES (4, 'Kamery kolem vozu');
INSERT INTO vybava (id, nazev) VALUES (5, 'Prémiový audiosystém');
INSERT INTO vybava (id, nazev) VALUES (6, 'Klimatizace');
INSERT INTO vybava (id, nazev) VALUES (7, 'Bluetooth a USB');
INSERT INTO vybava (id, nazev) VALUES (8, 'Parkovací senzory');
INSERT INTO vybava (id, nazev) VALUES (9, 'Vyhřívaná přední sedadla');
INSERT INTO vybava (id, nazev) VALUES (10, 'Tempomat');
INSERT INTO vybava (id, nazev) VALUES (11, 'Vyšší světlá výška');
INSERT INTO vybava (id, nazev) VALUES (12, 'Tažné zařízení');
INSERT INTO vybava (id, nazev) VALUES (13, 'Couvací kamera');
INSERT INTO vybava (id, nazev) VALUES (14, 'Asistent jízdy v pruhu');
INSERT INTO vybava (id, nazev) VALUES (15, 'Střešní nosiče');
INSERT INTO vybava (id, nazev) VALUES (16, 'Velký nákladový prostor');
INSERT INTO vybava (id, nazev) VALUES (17, 'Posuvné boční dveře');
INSERT INTO vybava (id, nazev) VALUES (18, 'Ochranný obklad ložné plochy');
INSERT INTO vybava (id, nazev) VALUES (19, 'Sportovní podvozek');
INSERT INTO vybava (id, nazev) VALUES (20, 'Sportovní sedačky');
INSERT INTO vybava (id, nazev) VALUES (21, 'Kola z lehké slitiny');
INSERT INTO vybava (id, nazev) VALUES (22, 'Výkonné brzdy');
INSERT INTO vybava (id, nazev) VALUES (23, 'Volitelné jízdní režimy');
INSERT INTO vybava (id, nazev) VALUES (24, 'Pohon 4×4');
INSERT INTO vybava (id, nazev) VALUES (25, 'Uzávěrka diferenciálu');
INSERT INTO vybava (id, nazev) VALUES (26, 'Kryt ložné plochy');
INSERT INTO vybava (id, nazev) VALUES (27, 'Zesílené odpružení');

INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (1, 'BMW 530d xDrive', 1, 1, 'Nafta', 'Automat', 2020, 89000, 1149000, '#1b1f24');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (2, 'Mercedes-Benz E 300 de', 2, 1, 'Hybrid', 'Automat', 2021, 64000, 1249000, '#7a7f86');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (3, 'Audi A8 50 TDI', 3, 1, 'Nafta', 'Automat', 2019, 98000, 1399000, '#2a3b52');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (4, 'Porsche Panamera 4', 4, 1, 'Benzín', 'Automat', 2018, 71000, 1790000, '#6b1f2a');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (5, 'Lexus LS 500h', 5, 1, 'Hybrid', 'Automat', 2020, 55000, 1590000, '#cfd3d6');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (6, 'Škoda Fabia 1.0 TSI', 6, 2, 'Benzín', 'Manuál', 2021, 54000, 289000, '#b8322a');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (7, 'Škoda Octavia 2.0 TDI', 6, 2, 'Nafta', 'Manuál', 2019, 118000, 379000, '#2f5d8a');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (8, 'Volkswagen Golf 1.5 TSI', 7, 2, 'Benzín', 'Automat', 2020, 76000, 419000, '#4a5560');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (9, 'Toyota Corolla 1.8 Hybrid', 8, 2, 'Hybrid', 'Automat', 2021, 62000, 449000, '#b9c0c4');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (10, 'Hyundai i30 1.4 T-GDI', 9, 2, 'Benzín', 'Manuál', 2020, 69000, 319000, '#d9a441');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (11, 'Hyundai Tucson 1.6 CRDi', 9, 3, 'Nafta', 'Automat', 2018, 132000, 399000, '#5b6b4a');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (12, 'Škoda Kodiaq 2.0 TDI', 6, 3, 'Nafta', 'Automat', 2019, 104000, 689000, '#3b4a3f');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (13, 'Toyota RAV4 2.5 Hybrid', 8, 3, 'Hybrid', 'Automat', 2021, 58000, 769000, '#8c9aa3');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (14, 'Škoda Enyaq iV 80', 6, 3, 'Elektro', 'Automat', 2022, 41000, 849000, '#1d7a8c');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (15, 'BMW X5 xDrive30d', 1, 3, 'Nafta', 'Automat', 2019, 112000, 1099000, '#23272b');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (16, 'Citroën Berlingo 1.5 BlueHDi', 10, 4, 'Nafta', 'Manuál', 2021, 72000, 349000, '#c9a227');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (17, 'Renault Master L3H2', 11, 4, 'Nafta', 'Manuál', 2018, 158000, 389000, '#e8e8e4');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (18, 'Ford Transit Custom 2.0 TDCi', 12, 4, 'Nafta', 'Manuál', 2019, 126000, 459000, '#d6dadc');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (19, 'Mercedes-Benz Sprinter 316 CDI', 2, 4, 'Nafta', 'Manuál', 2019, 141000, 629000, '#9aa3a8');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (20, 'Volkswagen Transporter T6 2.0 TDI', 7, 4, 'Nafta', 'Automat', 2020, 98000, 1099000, '#3c5f9a');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (21, 'Mazda MX-5 2.0', 13, 5, 'Benzín', 'Manuál', 2019, 33000, 599000, '#8a1c1c');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (22, 'Audi TT 2.0 TFSI', 3, 5, 'Benzín', 'Automat', 2018, 62000, 749000, '#b8322a');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (23, 'Ford Mustang GT 5.0', 12, 5, 'Benzín', 'Manuál', 2019, 47000, 1099000, '#1f6f43');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (24, 'BMW M2 Competition', 1, 5, 'Benzín', 'Manuál', 2018, 52000, 1349000, '#2f5d8a');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (25, 'Porsche 911 Carrera', 4, 5, 'Benzín', 'Automat', 2017, 48000, 2390000, '#f2b705');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (26, 'Mitsubishi L200 2.2 DI-D', 14, 6, 'Nafta', 'Manuál', 2018, 118000, 559000, '#8f2d2d');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (27, 'Isuzu D-Max 1.9 DDi', 15, 6, 'Nafta', 'Manuál', 2020, 79000, 679000, '#4f6b3f');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (28, 'Toyota Hilux 2.4 D-4D', 8, 6, 'Nafta', 'Automat', 2020, 87000, 799000, '#cfd3d6');
INSERT INTO auta (id, nazev, znacka_id, kategorie_id, palivo, prevodovka, rok, najezd_km, cena, barva) VALUES (29, 'Ford Ranger 2.0 EcoBlue', 12, 6, 'Nafta', 'Automat', 2021, 61000, 959000, '#3a3f44');

INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (1, 1);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (1, 2);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (1, 3);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (1, 4);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (1, 5);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (2, 1);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (2, 2);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (2, 3);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (2, 4);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (2, 5);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (3, 1);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (3, 2);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (3, 3);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (3, 4);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (3, 5);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (4, 1);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (4, 2);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (4, 3);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (4, 4);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (4, 5);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (5, 1);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (5, 2);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (5, 3);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (5, 4);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (5, 5);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (6, 6);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (6, 7);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (6, 8);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (6, 9);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (6, 10);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (7, 6);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (7, 7);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (7, 8);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (7, 9);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (7, 10);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (8, 6);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (8, 7);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (8, 8);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (8, 9);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (8, 10);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (9, 6);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (9, 7);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (9, 8);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (9, 9);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (9, 10);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (10, 6);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (10, 7);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (10, 8);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (10, 9);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (10, 10);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (11, 11);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (11, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (11, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (11, 14);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (11, 15);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (12, 11);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (12, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (12, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (12, 14);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (12, 15);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (13, 11);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (13, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (13, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (13, 14);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (13, 15);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (14, 11);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (14, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (14, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (14, 14);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (14, 15);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (15, 11);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (15, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (15, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (15, 14);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (15, 15);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (16, 16);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (16, 17);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (16, 18);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (16, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (16, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (17, 16);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (17, 17);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (17, 18);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (17, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (17, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (18, 16);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (18, 17);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (18, 18);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (18, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (18, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (19, 16);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (19, 17);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (19, 18);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (19, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (19, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (20, 16);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (20, 17);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (20, 18);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (20, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (20, 13);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (21, 19);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (21, 20);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (21, 21);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (21, 22);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (21, 23);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (22, 19);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (22, 20);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (22, 21);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (22, 22);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (22, 23);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (23, 19);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (23, 20);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (23, 21);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (23, 22);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (23, 23);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (24, 19);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (24, 20);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (24, 21);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (24, 22);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (24, 23);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (25, 19);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (25, 20);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (25, 21);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (25, 22);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (25, 23);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (26, 24);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (26, 25);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (26, 26);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (26, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (26, 27);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (27, 24);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (27, 25);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (27, 26);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (27, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (27, 27);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (28, 24);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (28, 25);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (28, 26);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (28, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (28, 27);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (29, 24);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (29, 25);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (29, 26);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (29, 12);
INSERT INTO auta_vybava (auto_id, vybava_id) VALUES (29, 27);

-- Ukázková poptávka
INSERT INTO poptavky (auto_id, jmeno, telefon, zprava) VALUES (7, 'Jan Novák', '+420 777 123 456', 'Dobrý den, zajímá mě vůz Škoda Octavia 2.0 TDI.');

-- ============================================================
--  UKÁZKOVÉ DOTAZY (zkus si je spustit jednotlivě)
-- ============================================================
-- 1) Všechna auta do 500 000 Kč, od nejlevnějšího:
--    SELECT nazev, cena FROM v_auta WHERE cena <= 500000 ORDER BY cena;
--
-- 2) Kolik aut je v každé kategorii:
--    SELECT k.nazev, COUNT(*) AS pocet FROM auta a JOIN kategorie k ON k.id = a.kategorie_id GROUP BY k.nazev;
--
-- 3) Výbava konkrétního auta (id 7):
--    SELECT v.nazev FROM auta_vybava av JOIN vybava v ON v.id = av.vybava_id WHERE av.auto_id = 7;
--
-- 4) Vyhledávání podle názvu (jako vyhledávací řádek na webu):
--    SELECT nazev, cena FROM v_auta WHERE nazev LIKE '%golf%';
--
-- 5) Poptávky s názvem auta:
--    SELECT p.jmeno, p.telefon, a.nazev FROM poptavky p LEFT JOIN auta a ON a.id = p.auto_id;
