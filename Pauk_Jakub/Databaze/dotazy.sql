-- Penalty Simulator – ukázkové dotazy
USE penalty_simulator;

-- 1) Všechny týmy seřazené podle názvu (ORDER BY)
SELECT nazev, zkratka
FROM tymy
ORDER BY nazev;

-- 2) Týmy, které mají v názvu „Praha“ (WHERE + LIKE)
SELECT nazev
FROM tymy
WHERE nazev LIKE '%Praha%';

-- 3) Výsledky všech zápasů od nejnovějšího (JOIN přes 4 tabulky)
--    zapasy_tymy je v dotazu dvakrát: jednou pro domácí (d), jednou pro hosty (h)
SELECT z.odehrano, hr.jmeno AS hrac,
       td.nazev AS domaci, d.goly AS goly_domaci,
       h.goly AS goly_hoste, th.nazev AS hoste
FROM zapasy z
JOIN hraci hr ON hr.id = z.hrac_id
JOIN zapasy_tymy d ON d.zapas_id = z.id AND d.strana = 'domaci'
JOIN tymy td ON td.id = d.tym_id
JOIN zapasy_tymy h ON h.zapas_id = z.id AND h.strana = 'hoste'
JOIN tymy th ON th.id = h.tym_id
ORDER BY z.odehrano DESC;

-- 4) Zápasy jednoho hráče (JOIN + WHERE)
SELECT z.id, z.odehrano
FROM zapasy z
JOIN hraci hr ON hr.id = z.hrac_id
WHERE hr.jmeno = 'kuba'
ORDER BY z.odehrano;

-- 5) Kolik zápasů odehrál každý hráč (LEFT JOIN + GROUP BY)
--    LEFT JOIN ukáže i hráče, který zatím nehrál (bude mít 0)
SELECT hr.jmeno, COUNT(z.id) AS pocet_zapasu
FROM hraci hr
LEFT JOIN zapasy z ON z.hrac_id = hr.id
GROUP BY hr.jmeno
ORDER BY pocet_zapasu DESC;

-- 6) Kolik gólů dal každý tým celkem (JOIN + GROUP BY)
SELECT t.nazev, SUM(zt.goly) AS goly_celkem
FROM tymy t
JOIN zapasy_tymy zt ON zt.tym_id = t.id
GROUP BY t.nazev
ORDER BY goly_celkem DESC;
