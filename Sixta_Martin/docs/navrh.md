# Návrh projektu – Hebká (e-shop s pleťovou kosmetikou)

## Téma

**Hebká** je e-shop s pleťovou kosmetikou (skin care). Zákazník si v katalogu
vybere přípravek podle kategorie (čištění, hydratace, séra, ochrana před sluncem …),
přečte si hlavní složku a kdy se používá, vloží ho do košíku a objedná.
Administrátor přidává produkty, mění ceny a sklad a vyřizuje objednávky.

- **Sortiment:** čisticí gely a micelární vody, krémy, séra, opalovací krémy,
  pleťové masky, péče o oči a rty.
- **Pro koho:** kdo chce jednoduchou péči o pleť a neví, čím začít.
- **Školní projekt:** nic se doopravdy neplatí ani neposílá. Platba je jen volba
  „dobírka / převod“. Produkty i značka jsou vymyšlené.

## Z čeho se projekt skládá

| Část | Technologie | K čemu slouží |
|------|-------------|---------------|
| Zákaznická část | Python + Flask, HTML, CSS | katalog, detail, registrace, košík, objednávka, moje objednávky |
| Administrace | Python + Flask, HTML, CSS | správa produktů, stavy objednávek, statistiky (3. bod) |
| Databáze | SQLite (jeden soubor `hebka.db`) | uživatelé, produkty, kategorie, doprava, objednávky |

## Jak to celé funguje (jednou větou)

Prohlížeč pošle požadavek (např. „chci stránku `/katalog`“) → `app.py` si přes
`databaze.py` vezme data z databáze → vloží je do HTML šablony → pošle hotovou
stránku zpátky do prohlížeče.

## Stránky webu

| Adresa | Šablona | Co na ní je | Stav |
|--------|---------|-------------|------|
| `/` | `uvod.html` | jen fotky produktů, klik otevře detail | ✅ |
| `/katalog` | `katalog.html` | produkty z DB, filtr podle kategorie, hledání, řazení | ✅ |
| `/produkt/<id>` | `produkt.html` | detail: cena, sklad, popis, parametry, doprava, podobné produkty, přidání do košíku | ✅ |
| `/doprava` | `doprava.html` | způsoby dopravy (z DB) a platby | ✅ |
| `/o-projektu` | `o_projektu.html` | autor, technologie, ER diagram | ✅ |
| `/registrace`, `/prihlaseni`, `/odhlaseni` | `registrace.html`, `prihlaseni.html` | účet zákazníka | ✅ 2. bod |
| `/kosik` | `kosik.html` | košík: změna počtu, odebrání, celková cena | ✅ 2. bod |
| `/objednat` | `objednat.html` | adresa, doprava, platba → objednávka v transakci | ✅ 2. bod |
| `/moje-objednavky`, `/objednavka/<id>` | `moje_objednavky.html`, `objednavka.html` | historie a detail objednávky | ✅ |
| `/admin/...` | | administrace | ⏳ 3. bod |

## Datové toky (co – odkud – kam)

Jako obrázek: [`static/datovy_tok.svg`](../static/datovy_tok.svg) (je i na stránce O projektu).

```mermaid
flowchart LR
    Z([Zákazník])
    A([Administrátor])

    subgraph WEB [Webová aplikace app.py]
        UCET[Registrace a přihlášení]
        KAT[Katalog a detail]
        KOS[Košík]
        OBJ[Objednávka]
        HIST[Moje objednávky]
        ADM[Administrace]
    end

    DB[(Databáze hebka.db)]

    Z --> UCET
    Z --> KAT
    Z --> HIST
    A --> ADM

    UCET -- "nový uživatel" --> DB
    DB -- "kontrola e-mailu a hesla" --> UCET
    DB -- "produkty, kategorie" --> KAT
    KAT -- "vybraný produkt" --> KOS
    KOS -- "obsah košíku" --> OBJ
    OBJ -- "objednávka, položky, sklad mínus" --> DB
    DB -- "objednávky zákazníka" --> HIST
    ADM -- "produkty, ceny, sklad, stavy" --> DB
    DB -- "statistiky" --> ADM
```

| Co (data) | Odkud – kde vznikají | Kam – kde se ukládají | Kdo je pak čte |
|-----------|----------------------|-----------------------|----------------|
| účet (jméno, e-mail, otisk hesla) | formulář registrace | tabulka `uzivatel` | přihlášení, objednávka |
| produkty, kategorie | administrace (a skript `data.sql`) | `produkt`, `kategorie`, `produkt_kategorie` | katalog, detail, košík |
| obrázky produktů | soubory ve složce `static/obrazky/` | v DB jen název souboru (`produkt.obrazek`) | katalog, detail, košík |
| způsoby dopravy | skript `data.sql` | `zpusob_dopravy` | stránka Doprava, objednávka |
| obsah košíku | tlačítko „Do košíku“ | **session** (cookie v prohlížeči), ne databáze | košík, objednávka |
| objednávka a položky | tlačítko „Závazně objednat“ | `objednavka`, `polozka_objednavky` | moje objednávky, administrace |
| počet kusů na skladě | objednávka (ubere), administrace (změní) | `produkt.sklad` | katalog, kontrola při objednání |
| stav objednávky | administrace | `objednavka.stav_id` | moje objednávky |

## Proč je košík v session a ne v databázi

Session je malá paměť, kterou si server pamatuje pro každý prohlížeč zvlášť.
Košík do databáze nedávám, protože ho může mít i nepřihlášený návštěvník a většina
košíků se nikdy neobjedná. Do databáze se zapíše až **hotová objednávka**.

## Jak probíhá objednávka (transakce)

```
Košík ──▶ Objednat ──▶ přihlášený? ──▶ adresa, doprava, platba ──▶ kontrola formuláře
                                                                          │
              ┌──────────────────── jedna transakce ──────────────────────▼─┐
              │ BEGIN                                                       │
              │ INSERT objednavka (s cenou dopravy v den nákupu)            │
              │ pro každý produkt:                                          │
              │     UPDATE produkt SET sklad = sklad - ? WHERE sklad >= ?   │
              │     (nezměnil se žádný řádek? → málo kusů → chyba)          │
              │     INSERT polozka_objednavky (s cenou v den nákupu)        │
              │ COMMIT        … při jakékoli chybě ROLLBACK = nic se neuloží│
              └─────────────────────────────────────────────────────────────┘
```

## Plán práce

| Fáze | Termín | Co má být hotové |
|------|--------|------------------|
| 1 | konec října | téma, kostra webu s navigací, návrh všech tabulek, ER diagram, `schema.sql` ✅ |
| 2 | konec listopadu | katalog z databáze (filtr, hledání, řazení, detail), registrace a přihlášení, košík, objednávka v transakci ✅ |
| 3 | konec prosince | administrace, UPDATE/DELETE dotazy, testy, kompletní dokumentace |
