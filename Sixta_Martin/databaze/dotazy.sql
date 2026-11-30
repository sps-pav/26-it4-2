-- =====================================================================
--  Hebká – UKÁZKOVÉ DOTAZY (SELECT)
-- =====================================================================
--  Každý dotaz jde spustit samostatně, např. v DB Browser for SQLite
--  (záložka Execute SQL → označit dotaz → Ctrl+Enter).
--  Na začátku každého je napsané, CO ukazuje a KDE ho používá web.
--
--  V aplikaci (app.py) jsou místo konkrétních hodnot otazníky ?
--  = parametrizované dotazy, hodnota se doplní zvlášť (ochrana proti SQL injection).
-- =====================================================================


-- 1) WHERE + ORDER BY
--    Katalog: všechny produkty, které jsou v nabídce, od nejlevnějšího.
--    Web: stránka /katalog s řazením "od nejlevnějšího"
SELECT id, nazev, cena_kc, sklad
FROM produkt
WHERE je_aktivni = 1
ORDER BY cena_kc ASC;


-- 2) LIKE
--    Hledání: produkty, které mají v názvu, popisu nebo hlavní složce slovo "krém".
--    % = cokoli před a za hledaným textem.
--    Web: políčko Hledat v katalogu
SELECT id, nazev, hlavni_slozka
FROM produkt
WHERE je_aktivni = 1
  AND (nazev LIKE '%krém%' OR popis LIKE '%krém%' OR hlavni_slozka LIKE '%krém%');


-- 3) VNOŘENÝ DOTAZ (poddotaz) + IN
--    Filtr podle kategorie: produkty z kategorie číslo 7 (Citlivá pleť).
--    Vnitřní SELECT vrátí čísla produktů v kategorii, vnější podle nich vybere produkty.
--    Web: výběr kategorie v katalogu
SELECT id, nazev, cena_kc
FROM produkt
WHERE je_aktivni = 1
  AND id IN (SELECT produkt_id FROM produkt_kategorie WHERE kategorie_id = 7)
ORDER BY nazev;


-- 4) JOIN přes vazební tabulku (vztah M:N)
--    Do jakých kategorií patří produkt číslo 7 (Opalovací krém SPF 50).
--    Web: detail produktu /produkt/7
SELECT k.nazev
FROM kategorie k
JOIN produkt_kategorie pk ON pk.kategorie_id = k.id
WHERE pk.produkt_id = 7
ORDER BY k.id;


-- 5) LEFT JOIN + GROUP BY + COUNT
--    Kolik produktů (v nabídce) je v každé kategorii.
--    LEFT JOIN: ukáže i kategorii, ve které zatím není žádný produkt (s nulou).
SELECT k.id, k.nazev, COUNT(p.id) AS pocet_produktu
FROM kategorie k
LEFT JOIN produkt_kategorie pk ON pk.kategorie_id = k.id
LEFT JOIN produkt p            ON p.id = pk.produkt_id AND p.je_aktivni = 1
GROUP BY k.id, k.nazev
ORDER BY k.id;


-- 6) POHLED (VIEW)
--    Objednávky zákazníka číslo 1, nejnovější nahoře, s celkovou cenou.
--    Web: stránka Moje objednávky
SELECT objednavka_id, vytvoreno, stav, doprava, pocet_kusu, celkem_kc
FROM v_objednavka_prehled
WHERE uzivatel_id = 1
ORDER BY vytvoreno DESC;


-- 7) JOIN + výpočet
--    Co je v objednávce číslo 1 a kolik stála každá položka.
--    Web: detail objednávky /objednavka/1
SELECT p.nazev,
       po.mnozstvi,
       po.cena_za_kus_kc,
       po.mnozstvi * po.cena_za_kus_kc AS mezisoucet_kc
FROM polozka_objednavky po
JOIN produkt p ON p.id = po.produkt_id
WHERE po.objednavka_id = 1;


-- 8) HISTORIE CEN
--    Za kolik se produkt prodal v objednávce a kolik stojí dnes.
--    Ukazuje, proč je cena uložená i v položce objednávky.
SELECT po.objednavka_id,
       p.nazev,
       po.cena_za_kus_kc AS cena_pri_nakupu,
       p.cena_kc         AS cena_dnes
FROM polozka_objednavky po
JOIN produkt p ON p.id = po.produkt_id
WHERE po.cena_za_kus_kc <> p.cena_kc;


-- 9) SUM + GROUP BY + ORDER BY + LIMIT
--    Tři nejprodávanější produkty (podle prodaných kusů), bez zrušených objednávek.
--    (bude se hodit do administrace ve 3. bodě)
SELECT p.nazev, SUM(po.mnozstvi) AS prodano_kusu
FROM polozka_objednavky po
JOIN produkt p    ON p.id = po.produkt_id
JOIN objednavka o ON o.id = po.objednavka_id
WHERE o.stav_id <> 4                -- 4 = zrušená
GROUP BY p.id, p.nazev
ORDER BY prodano_kusu DESC
LIMIT 3;


-- 10) Tržby podle kategorie (JOIN přes 4 tabulky, SUM, GROUP BY)
--     Pozor: produkt ve dvou kategoriích se započítá do obou.
SELECT k.nazev AS kategorie,
       SUM(po.mnozstvi * po.cena_za_kus_kc) AS trzba_kc
FROM polozka_objednavky po
JOIN objednavka o         ON o.id = po.objednavka_id
JOIN produkt_kategorie pk ON pk.produkt_id = po.produkt_id
JOIN kategorie k          ON k.id = pk.kategorie_id
WHERE o.stav_id <> 4
GROUP BY k.id, k.nazev
ORDER BY trzba_kc DESC;


-- 11) HAVING
--     Zákazníci, kteří u nás celkem utratili víc než 1 000 Kč.
--     WHERE filtruje řádky PŘED seskupením, HAVING filtruje skupiny PO něm.
SELECT u.jmeno, u.prijmeni,
       COUNT(DISTINCT o.id)                 AS pocet_objednavek,
       SUM(po.mnozstvi * po.cena_za_kus_kc) AS utraceno_kc
FROM uzivatel u
JOIN objednavka o          ON o.uzivatel_id = u.id
JOIN polozka_objednavky po ON po.objednavka_id = o.id
WHERE o.stav_id <> 4
GROUP BY u.id, u.jmeno, u.prijmeni
HAVING SUM(po.mnozstvi * po.cena_za_kus_kc) > 1000
ORDER BY utraceno_kc DESC;


-- 12) VNOŘENÝ DOTAZ + AVG
--     Produkty dražší, než je průměrná cena produktů v nabídce.
SELECT nazev, cena_kc
FROM produkt
WHERE je_aktivni = 1
  AND cena_kc > (SELECT AVG(cena_kc) FROM produkt WHERE je_aktivni = 1)
ORDER BY cena_kc DESC;


-- 13) LEFT JOIN + IS NULL
--     Produkty, které si zatím nikdo neobjednal.
SELECT p.nazev
FROM produkt p
LEFT JOIN polozka_objednavky po ON po.produkt_id = p.id
WHERE po.produkt_id IS NULL
ORDER BY p.nazev;


-- 14) AVG, MIN, MAX nad pohledem
--     Průměrná, nejmenší a největší objednávka (bez zrušených).
SELECT COUNT(*)                 AS pocet_objednavek,
       ROUND(AVG(celkem_kc), 0) AS prumer_kc,
       MIN(celkem_kc)           AS nejmensi_kc,
       MAX(celkem_kc)           AS nejvetsi_kc
FROM v_objednavka_prehled
WHERE stav <> 'zrušená';
