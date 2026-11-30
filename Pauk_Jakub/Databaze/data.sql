-- Penalty Simulator – vzorová data
-- Spouští se až po schema.sql (tabulky už musí existovat)
USE penalty_simulator;

-- týmy (stejné jako ve hře)
INSERT INTO tymy (nazev, zkratka) VALUES
    ('Sparta Praha', 'SPA'),
    ('Slavia Praha', 'SLA'),
    ('FC Barcelona', 'BAR'),
    ('Bayern Mnichov', 'BAY'),
    ('Borussia Dortmund', 'BVB');

-- hráči (hesla: kuba123, petr123, anna123 – uložená jen jako hash)
INSERT INTO hraci (jmeno, heslo_hash) VALUES
    ('kuba', '$2y$10$NN8MBeLxe.ORX/sAFg4MB.e1/Zy/C76mN5qpPBsUegEugv.bY1rUm'),
    ('petr', '$2y$10$KKcHqUNdIWHXDyhMfchakuxExJ.EwH4wfyXx5FLtVXFWb525RPg1K'),
    ('anna', '$2y$10$WPdGjv6/0WEkcFkVR/mun.LYdWAGqdNPPKEvuw/85hQz7lzCxmESG');

-- zápasy (kdo hrál a kdy)
INSERT INTO zapasy (hrac_id, odehrano) VALUES
    (1, '2026-11-20 16:30:00'),
    (1, '2026-11-21 18:05:00'),
    (2, '2026-11-21 19:40:00'),
    (3, '2026-11-22 14:15:00');

-- týmy v zápasech a jejich góly (2 řádky na každý zápas)
INSERT INTO zapasy_tymy (zapas_id, tym_id, strana, goly) VALUES
    (1, 1, 'domaci', 4),
    (1, 2, 'hoste', 3),
    (2, 1, 'domaci', 2),
    (2, 3, 'hoste', 4),
    (3, 4, 'domaci', 5),
    (3, 5, 'hoste', 2),
    (4, 3, 'domaci', 3),
    (4, 2, 'hoste', 3);
