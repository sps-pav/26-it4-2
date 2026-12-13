-- 1. JOIN + WHERE + ORDER BY: produkty v konkrétní kategorii seřazené podle ceny
SELECT p.id_produkt, p.nazev, p.cena, p.sklad, k.nazev AS kategorie
FROM produkt p
JOIN produkt_kategorie pk ON pk.id_produkt = p.id_produkt
JOIN kategorie k ON k.id_kategorie = pk.id_kategorie
WHERE p.viditelny = 1 AND k.id_kategorie = 1
ORDER BY p.cena ASC;

-- 2. LIKE + ORDER BY: vyhledávání podle začátku názvu
SELECT id_produkt, nazev, cena
FROM produkt
WHERE viditelny = 1 AND nazev LIKE 'Mon%'
ORDER BY cena DESC;

-- 3. LEFT JOIN + GROUP BY: všechny produkty včetně těch bez objednávek
SELECT p.nazev, COALESCE(SUM(po.mnozstvi), 0) AS prodano_kusu
FROM produkt p
LEFT JOIN polozka_objednavky po ON po.id_produkt = p.id_produkt
GROUP BY p.id_produkt, p.nazev
ORDER BY prodano_kusu DESC;

-- 4. GROUP BY + HAVING: zákazníci, kteří utratili více než 500 Kč
SELECT u.jmeno, SUM(po.mnozstvi * po.cena_za_kus) AS utraceno
FROM uzivatel u
JOIN objednavka o ON o.id_uzivatel = u.id_uzivatel
JOIN polozka_objednavky po ON po.id_objednavka = o.id_objednavka
WHERE o.id_stav <> 4
GROUP BY u.id_uzivatel, u.jmeno
HAVING SUM(po.mnozstvi * po.cena_za_kus) > 500;

-- 5. Vnořený dotaz (poddotaz): produkty dražší než průměrná cena
SELECT nazev, cena
FROM produkt
WHERE viditelny = 1 AND cena > (SELECT AVG(cena) FROM produkt WHERE viditelny = 1)
ORDER BY cena DESC;
