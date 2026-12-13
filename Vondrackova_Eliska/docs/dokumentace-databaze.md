# Databáze e-shopu Listnatec

Soubory: `database/schema.sql` (DDL tabulek a indexu), `database/data.sql` (vzorová data), `database/dotazy.sql` (SELECT dotazy).
Systém: SQLite (s aktivovanými cizími klíči `PRAGMA foreign_keys = ON;`).

## Tabulky (11)

| Tabulka | Účel | Primární klíč |
|---|---|---|
| `role` | role uživatele (zákazník, administrátor, skladník) | `id_role` |
| `uzivatel` | zákazníci a administrátoři, heslo jen jako hash | `id_uzivatel` |
| `kategorie` | kategorie květin | `id_kategorie` |
| `produkt` | květiny (cena, sklad, péče) | `id_produkt` |
| `produkt_kategorie` | M:N produkt ↔ kategorie | `(id_produkt, id_kategorie)` |
| `stav_objednavky` | nová / zaplacená / odeslaná / zrušená | `id_stav` |
| `zpusob_platby` | simulovaná platba | `id_platba` |
| `objednavka` | hlavička objednávky a dodací údaje | `id_objednavka` |
| `polozka_objednavky` | M:N objednávka ↔ produkt (množství, cena za kus) | `(id_objednavka, id_produkt)` |
| `kosik_polozka` | M:N uživatel ↔ produkt (košík) | `(id_uzivatel, id_produkt)` |
| `kontaktni_zprava` | zprávy z kontaktního formuláře | `id_zprava` |
