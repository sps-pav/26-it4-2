# Vývojové diagramy – Hebká

Tři klíčové mechaniky e-shopu. Diagramy jsou v jazyce Mermaid (GitHub je vykreslí sám),
jako obrázky jsou ve složce `static/diagramy/` a na stránce **O projektu**.

## 1. Přidání produktu do košíku

Kód: `app.py` → funkce `kosik_pridat()`

```mermaid
flowchart TD
    A([Klik na Do košíku]) --> B["Přečti číslo produktu a počet kusů z formuláře"]
    B --> C{"Produkt existuje a je v nabídce?"}
    C -- ne --> X1["Hláška: produkt neexistuje"] --> K1([Katalog])
    C -- ano --> D{"Počet kusů je číslo aspoň 1?"}
    D -- ne --> X2["Hláška: aspoň 1 kus"] --> K2([Detail produktu])
    D -- ano --> E["nové množství = v košíku + nové kusy"]
    E --> F{"Nové množství větší než sklad?"}
    F -- ano --> X3["Hláška: tolik kusů nemáme"] --> K2
    F -- ne --> G["Ulož do session: košík"]
    G --> H([Stránka Košík])
```

## 2. Vytvoření objednávky (transakce)

Kód: `app.py` → `objednat()`, `databaze.py` → `vytvor_objednavku()`

```mermaid
flowchart TD
    A([Závazně objednat]) --> B{"Je zákazník přihlášený?"}
    B -- ne --> P([Přihlášení])
    B -- ano --> C{"Adresa, doprava a platba v pořádku?"}
    C -- ne --> F1["Hlášky o chybách"] --> A2([Formulář znovu])
    C -- ano --> T1["BEGIN"]
    T1 --> T2["INSERT objednavka s cenou dopravy"]
    T2 --> T3{"Je v košíku další produkt?"}
    T3 -- ano --> T4["UPDATE sklad = sklad - počet, jen když sklad stačí"]
    T4 --> T5{"Změnil se řádek?"}
    T5 -- ne --> R["ROLLBACK: neuloží se nic"] --> F2([Košík s hláškou])
    T5 -- ano --> T6["INSERT položka s dnešní cenou"] --> T3
    T3 -- ne --> CM["COMMIT"] --> V["Vyprázdni košík"] --> D([Detail objednávky])
```

## 3. Změna stavu objednávky v administraci

Kód: `app.py` → `admin_zmenit_stav()`, `databaze.py` → `zmen_stav_objednavky()`

Povolené změny: **nová → zaplacená / zrušená**, **zaplacená → odeslaná / zrušená**.
Odeslaná a zrušená jsou konečné stavy.

```mermaid
flowchart TD
    A([Admin vybere nový stav]) --> B{"Je přihlášený administrátor?"}
    B -- ne --> E([Chyba 403])
    B -- ano --> C["BEGIN"]
    C --> D{"Je změna povolená?"}
    D -- ne --> R["ROLLBACK a hláška"] --> L([Seznam objednávek])
    D -- ano --> U["UPDATE objednavka SET stav_id"]
    U --> Z{"Nový stav je zrušená?"}
    Z -- ano --> S["Vrať kusy na sklad: sklad = sklad + počet"] --> CM
    Z -- ne --> CM["COMMIT"]
    CM --> L
```
