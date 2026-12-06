-- Ukázky pokročilých dotazů (stejné dotazy používá aplikace v app.py).

-- 1) LEFT JOIN + SUM + GROUP BY: nejprodávanější produkty (i ty, které se neprodaly)
SELECT p.nazev, COALESCE(SUM(po.mnozstvi), 0) AS kusy
FROM produkty p LEFT JOIN polozky_objednavky po ON po.produkt_id = p.id
GROUP BY p.id ORDER BY kusy DESC LIMIT 3;

-- 2) GROUP BY + HAVING + SUM: tržby podle kategorie (jen kategorie s nenulovou tržbou)
SELECT k.nazev, SUM(po.mnozstvi * po.cena_za_kus) AS trzba, SUM(po.mnozstvi) AS kusy
FROM kategorie k
JOIN produkty p ON p.kategorie_id = k.id
JOIN polozky_objednavky po ON po.produkt_id = p.id
JOIN objednavky o ON o.id = po.objednavka_id
WHERE o.stav != 'zrusena'
GROUP BY k.id
HAVING SUM(po.mnozstvi * po.cena_za_kus) > 0
ORDER BY trzba DESC;

-- 3) COUNT a AVG nad pohledem: počet a průměrná hodnota objednávek
SELECT COUNT(*) AS pocet, AVG(celkem) AS prumer
FROM prehled_objednavek WHERE stav != 'zrusena';

-- 4) Poddotaz: produkty dražší než průměr
SELECT nazev, cena FROM produkty
WHERE aktivni = 1 AND cena > (SELECT AVG(cena) FROM produkty WHERE aktivni = 1)
ORDER BY cena DESC;

-- 5) Poddotaz IN: kopačky, které jsou skladem ve velikosti 43
SELECT nazev FROM produkty
WHERE id IN (
    SELECT pv.produkt_id FROM produkt_velikost pv
    JOIN velikosti v ON v.id = pv.velikost_id
    WHERE v.cislo = 43 AND pv.sklad > 0
);
