# ER diagram – Hebká (e-shop s pleťovou kosmetikou)

Diagram je napsaný v jazyce **Mermaid**. GitHub ho sám vykreslí jako obrázek,
když si tenhle soubor otevřeš na webu. Stejný diagram jako obrázek je v souboru
[`static/er_diagram.svg`](../static/er_diagram.svg): otevře se v prohlížeči a ukazuje
se i na stránce **O projektu**.

**Jak číst čáry:** `||` = právě jeden, `o{` = žádný nebo víc, `|{` = jeden nebo víc.
Například `UZIVATEL ||--o{ OBJEDNAVKA` znamená: jeden uživatel má žádnou nebo víc objednávek.

```mermaid
erDiagram
    UZIVATEL        ||--o{ OBJEDNAVKA         : "vytvořil"
    STAV_OBJEDNAVKY ||--o{ OBJEDNAVKA         : "je ve stavu"
    ZPUSOB_DOPRAVY  ||--o{ OBJEDNAVKA         : "doručí se"
    OBJEDNAVKA      ||--|{ POLOZKA_OBJEDNAVKY : "obsahuje"
    PRODUKT         ||--o{ POLOZKA_OBJEDNAVKY : "je v"
    PRODUKT         ||--o{ PRODUKT_KATEGORIE  : "patří do"
    KATEGORIE       ||--o{ PRODUKT_KATEGORIE  : "obsahuje"

    UZIVATEL {
        int  id PK
        text jmeno
        text prijmeni
        text email UK
        text heslo_hash
        int  je_admin
        text registrovan
    }
    KATEGORIE {
        int  id PK
        text nazev UK
        text popis
    }
    PRODUKT {
        int  id PK
        text nazev UK
        text popis
        int  cena_kc
        int  sklad
        int  objem_ml
        text hlavni_slozka
        text pouziti
        text obrazek
        int  je_aktivni
    }
    PRODUKT_KATEGORIE {
        int produkt_id PK, FK
        int kategorie_id PK, FK
    }
    ZPUSOB_DOPRAVY {
        int  id PK
        text nazev UK
        int  cena_kc
    }
    STAV_OBJEDNAVKY {
        int  id PK
        text nazev UK
    }
    OBJEDNAVKA {
        int  id PK
        int  uzivatel_id FK
        int  stav_id FK
        int  doprava_id FK
        int  cena_dopravy_kc
        text platba
        text adresa
        text vytvoreno
    }
    POLOZKA_OBJEDNAVKY {
        int objednavka_id PK, FK
        int produkt_id PK, FK
        int mnozstvi
        int cena_za_kus_kc
    }
```

`PK` = primární klíč (jednoznačně určuje řádek), `FK` = cizí klíč (odkaz do jiné tabulky),
`UK` = unikátní hodnota (nesmí se opakovat).

## Vztahy

| Vztah | Typ | Co to znamená | Co se stane při mazání |
|-------|-----|---------------|------------------------|
| uzivatel → objednavka | 1:N | jeden zákazník má víc objednávek | **RESTRICT** – zákazníka s objednávkami smazat nejde (objednávky jsou doklady) |
| stav_objednavky → objednavka | 1:N | v jednom stavu je víc objednávek | **RESTRICT** – používaný stav smazat nejde |
| zpusob_dopravy → objednavka | 1:N | jednou dopravou jde víc objednávek | **RESTRICT** – používanou dopravu smazat nejde |
| produkt ↔ kategorie | **M:N** | produkt je ve víc kategoriích, v kategorii je víc produktů. Vazební tabulka `produkt_kategorie` | **CASCADE** – se smazaným produktem nebo kategorií zmizí i zařazení |
| objednavka ↔ produkt | **M:N** | v objednávce je víc produktů, produkt je ve víc objednávkách. Vazební tabulka `polozka_objednavky` **s vlastními sloupci** `mnozstvi` a `cena_za_kus_kc` | **CASCADE** ze strany objednávky, **RESTRICT** ze strany produktu (prodaný produkt smazat nejde, jen skrýt přes `je_aktivni = 0`) |

## Další objekty v databázi

| Objekt | K čemu je |
|--------|-----------|
| pohled `v_objednavka_prehled` | objednávka + jméno zákazníka + stav + doprava + spočítaná celková cena |
| index `idx_objednavka_uzivatel` | zrychlí stránku „Moje objednávky“ (`WHERE uzivatel_id = ?`) |
| index `idx_produkt_kategorie_kategorie` | zrychlí filtr katalogu podle kategorie (`WHERE kategorie_id = ?`) |

## Proč jsou ceny uložené i v objednávce

Když produkt zítra zdražím, stará objednávka musí pořád ukazovat cenu, za kterou se
opravdu koupila. Proto má `polozka_objednavky` vlastní `cena_za_kus_kc` a `objednavka`
vlastní `cena_dopravy_kc`. Do nich se při objednání **zkopíruje aktuální cena**.

## Normalizace (BCNF)

Tabulka je v BCNF, když každý sloupec závisí **jen na celém klíči** a na ničem jiném.
Jinými slovy: žádná informace se v tabulce zbytečně neopakuje.

| Tabulka | Klíč | Proč je v BCNF |
|---------|------|----------------|
| uzivatel | `id` (a taky `email`) | všechny sloupce popisují jednoho uživatele, nic jiného je neurčuje |
| kategorie | `id` (a taky `nazev`) | jen název a popis kategorie |
| produkt | `id` (a taky `nazev`) | všechny sloupce popisují jeden produkt; kategorie nejsou uložené tady, ale ve vazební tabulce |
| produkt_kategorie | `(produkt_id, kategorie_id)` | jen klíč, žádné další sloupce |
| zpusob_dopravy | `id` (a taky `nazev`) | jen název a cena dopravy |
| stav_objednavky | `id` (a taky `nazev`) | jen název stavu; název se neopakuje u každé objednávky |
| objednavka | `id` | jméno zákazníka ani název stavu tu nejsou, jen odkaz (FK). `cena_dopravy_kc` **nezávisí** na `doprava_id`: dvě objednávky stejnou dopravou můžou mít různou cenu (doprava mezitím zdražila) |
| polozka_objednavky | `(objednavka_id, produkt_id)` | `mnozstvi` i `cena_za_kus_kc` závisí na celém klíči: na tom, který produkt a ve které objednávce |

## Proč je obrázek jen název souboru

Ve sloupci `produkt.obrazek` je jen název souboru (např. `serum_vitamin_c.svg`),
samotný obrázek leží ve složce `static/obrazky/`. Databáze tak zůstane malá
a obrázek jde vyměnit bez sahání do databáze.
