# Uživatelský manuál – Hebká

> Rozpracovaná verze (2. kontrolní bod). Administrace přibude ve 3. bodě.

## 1. Spuštění

- **Windows:** dvakrát klikni na `spustit_windows.bat`
- **Mac:** dvakrát klikni na `spustit_mac.command`
- Otevři v prohlížeči **http://127.0.0.1:8000**

Databáze (soubor `hebka.db`) se vytvoří sama při prvním spuštění.
Chceš začít znovu s původními daty? Vypni web, smaž `hebka.db` a spusť web znovu.

## 2. Účty na vyzkoušení

| E-mail | Heslo | Role |
|--------|-------|------|
| `jan.novak@example.com` | `heslo123` | zákazník (má 2 objednávky) |
| `eva.mala@example.com` | `heslo123` | zákazník |
| `petr.dvorak@example.com` | `heslo123` | zákazník |
| `admin@hebka.example` | `admin123` | administrátor (administrace až ve 3. bodě) |

Vlastní účet si vytvoříš přes **Registrace** vpravo nahoře.

## 3. Nákup krok za krokem

1. **Katalog** – vyber kategorii, napiš do políčka Hledat třeba `sérum` nebo `kofein`,
   vyber řazení a klikni na **Filtrovat**.
2. Klikni na produkt → **detail** (objem, hlavní složka, kdy používat, kategorie).
3. Zadej počet kusů a klikni **Do košíku**.
4. **Košík** – můžeš změnit počet kusů (**Změnit**) nebo produkt **Odebrat**. Dole je celková cena.
5. **Objednat** – když nejsi přihlášený, web tě pošle na přihlášení.
6. Vyplň adresu, vyber dopravu a platbu a klikni **Závazně objednat**.
7. Ukáže se potvrzení s číslem objednávky. Všechny objednávky najdeš v **Moje objednávky**.

## 4. Chybové hlášky

| Hláška | Co se stalo |
|--------|-------------|
| Tolik kusů nemáme. Na skladě je X ks. | chceš víc kusů, než je na skladě (počítá se i to, co už máš v košíku) |
| Počet kusů musí být aspoň 1. | zadal(a) jsi 0, záporné číslo nebo text |
| Pro objednání se nejdřív přihlas. | objednávat může jen přihlášený zákazník |
| Produktu „…“ už není na skladě dost kusů. | mezitím ho koupil někdo jiný; objednávka se **vůbec neuložila** |
| Vyplň celou adresu … / Vyber způsob dopravy / platby. | ve formuláři objednávky něco chybí |
| Účet s tímhle e-mailem už existuje. | e-mail už někdo použil |
| Hesla se neshodují. / Heslo musí mít aspoň 6 znaků. | chyba v registraci |
| Špatný e-mail nebo heslo. | přihlášení se nepovedlo |
| Tuhle stránku jsme nenašli | adresa neexistuje (např. `/produkt/999`) |

## 5. Omezení

- Hledání nerozlišuje velká a malá písmena jen u písmen bez diakritiky
  (`SÉRUM` nenajde „Sérum“, `sérum` ano). Tak funguje SQLite.
- Košík je uložený v prohlížeči. V jiném prohlížeči nebo na jiném počítači je prázdný.
