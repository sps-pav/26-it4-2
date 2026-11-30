# Jak projekt upravit (i když ho vidíš poprvé)

Web musí při úpravách běžet (`python app.py`). Po uložení souboru stačí
v prohlížeči zmáčknout **F5** a změna je vidět. Když něco rozbiješ, Flask ukáže
chybovou stránku s popisem, co a na kterém řádku je špatně. `Ctrl + Z` v editoru vrátí změnu.

## Kde co je

| Chci změnit … | Soubor |
|---------------|--------|
| produkty, ceny, sklad, kategorie, dopravu | `databaze/data.sql` (pak smazat `hebka.db`, viz níže) |
| obrázek produktu | `static/obrazky/` |
| co dělá nějaká stránka | `app.py` (každá stránka = jedna funkce s `@app.route`) |
| práci s databází, objednávku | `databaze.py` |
| text na stránce | `templates/<název stránky>.html` |
| menu, logo, patičku | `templates/zaklad.html` |
| jak vypadá produkt v katalogu | `templates/katalog.html` |
| barvy, písmo, rozložení | `static/styl.css` |
| tabulky v databázi | `databaze/schema.sql` (a pak i `databaze/er_diagram.md`) |

## Důležité: databáze se vytváří jen jednou

Při prvním spuštění se z `schema.sql` a `data.sql` vytvoří soubor `hebka.db`.
**Když změníš `data.sql` nebo `schema.sql`, musíš `hebka.db` smazat** a spustit
web znovu, jinak se změna neprojeví. (Smažou se tím i nové registrace a objednávky.)

---

## 1. Přidat nový produkt

V `databaze/data.sql` najdi `INSERT INTO produkt` a před poslední řádek
(ten s `;` na konci) přidej nový řádek, třeba:

```sql
    (12, 'Pleťový olej', 'Vyživí suchou pleť.', 399, 10, 30, 'arganový olej', 'večer', 'pletovy_olej.jpg', 1),
```

Pořadí hodnot: číslo, název, popis, cena, sklad, objem v ml, hlavní složka,
kdy používat (`'ráno'`, `'večer'` nebo `'ráno i večer'`), název obrázku, 1 = v nabídce.
Texty jsou v apostrofech `'…'`, čísla bez nich. Řádky oddělují čárky, poslední končí středníkem.

Pak ho zařaď do kategorie v `INSERT INTO produkt_kategorie`, např. `(12, 2),`
(produkt 12 do kategorie 2 = Hydratace). Nakonec smaž `hebka.db`.

## 2. Dát k produktu vlastní fotku

1. Ulož fotku do složky `static/obrazky/`, ideálně **čtvercovou**, třeba `pletovy_olej.jpg`.
2. V `data.sql` u produktu napiš do sloupce obrázku přesně tenhle název souboru.
3. Smaž `hebka.db` a spusť web.

Chceš jen vyměnit existující obrázek? Ulož novou fotku pod **stejným názvem**
(např. místo `serum_vitamin_c.svg` dej `serum_vitamin_c.jpg` a v `data.sql` přepiš koncovku).
Fotky ber jen vlastní nebo z webů s volnou licencí (Unsplash, Pexels).

## 3. Změnit cenu nebo počet kusů

V `data.sql` přepiš číslo u produktu (4. hodnota = cena, 5. = sklad) a smaž `hebka.db`.

## 4. Přidat kategorii

V `data.sql` v `INSERT INTO kategorie` přidej řádek, např. `(8, 'Akné', 'Péče o problematickou pleť.'),`
a zařaď do ní produkty v `produkt_kategorie`. Na úvodní stránce a ve filtru se objeví sama.

## 5. Změnit barvy webu

Otevři `static/styl.css`. Hned nahoře v části `:root` jsou všechny barvy, např.:

```css
--hlavni: #9c4f5a;   /* starorůžová: hlavička, nadpisy, tlačítka */
```

Přepiš kód barvy na jiný (kódy barev najdeš, když do Googlu napíšeš „color picker“).

## 6. Přejmenovat obchod

V `templates/zaklad.html` přepiš `Hebká` v `<title>` a v logu (`🧴 Hebká`), patička je o pár řádků níž.

## 7. Přidat novou stránku (např. Kontakt)

Stránka = **funkce v `app.py`** + **šablona v `templates/`** + **odkaz v menu**.

**a) `app.py`** – vlož novou funkci k ostatním stránkám:

```python
@app.route("/kontakt")
def kontakt():
    """Kontaktní údaje."""
    return render_template("kontakt.html")
```

**b) `templates/kontakt.html`** – nový soubor:

```html
{% extends "zaklad.html" %}
{% block nazev %}Kontakt{% endblock %}

{% block obsah %}
<h1>Kontakt</h1>
<p>Napiš nám na e-mail …</p>
{% endblock %}
```

**c) `templates/zaklad.html`** – přidej do menu řádek:

```html
<a href="{{ url_for('kontakt') }}">Kontakt</a>
```

## 8. Změnit databázi (tabulky)

1. Uprav `databaze/schema.sql` (každá tabulka je jeden blok `CREATE TABLE`).
2. Uprav taky `data.sql`, aby seděl na nové sloupce.
3. Smaž `hebka.db` a spusť web.
4. Uprav diagram v `databaze/er_diagram.md`. Nový obrázek: zkopíruj kód diagramu
   (mezi ` ```mermaid ` a ` ``` `) na stránku **mermaid.live**, v panelu *Actions*
   klikni na *SVG* a ulož ho jako `static/er_diagram.svg`.

---

## Tahák k šablonám (Jinja)

| Zápis | Co dělá | Příklad |
|-------|---------|---------|
| `{{ … }}` | vypíše hodnotu | `{{ produkt.nazev }}` → Micelární voda |
| `{% for … %} … {% endfor %}` | opakuje kus HTML pro každou položku | jedna karta pro každý produkt |
| `{% if … %} … {% else %} … {% endif %}` | podmínka | skladem / vyprodáno |
| `{% extends "zaklad.html" %}` | „vezmi kostru ze zaklad.html“ | první řádek každé stránky |
| `{% block obsah %} … {% endblock %}` | místo v kostře, které stránka vyplní | obsah stránky |
| `{% include "_admin_menu.html" %}` | vloží jiný kousek šablony | menu administrace |
| `{# … #}` | komentář, do prohlížeče se nepošle | vysvětlivky |
| `{{ url_for('katalog') }}` | adresa stránky podle názvu funkce | `/katalog` |
