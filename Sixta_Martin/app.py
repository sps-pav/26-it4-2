"""
Hebká – e-shop s pleťovou kosmetikou
Spuštění: python app.py   →   v prohlížeči otevři http://127.0.0.1:8000

JAK TO FUNGUJE
  1. Prohlížeč chce nějakou stránku, třeba /katalog.
  2. Flask najde funkci, která má nad sebou @app.route("/katalog"), a spustí ji.
  3. Funkce si vezme data z databáze (funkce ze souboru databaze.py).
  4. Data pošle do HTML šablony (složka templates/) a hotová stránka jde do prohlížeče.

Soubor je rozdělený na části: POMOCNÉ FUNKCE, OBCHOD, ÚČET, KOŠÍK,
OBJEDNÁVKA, ADMINISTRACE a CHYBOVÉ STRÁNKY.
"""

import os
import sqlite3

from flask import Flask, render_template, request, redirect, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash

import databaze

# Vytvoření webové aplikace
app = Flask(__name__)

# Tajný klíč pro session (paměť pro košík a přihlášení). Bez něj session nefunguje.
app.secret_key = "hebka-skolni-projekt-2026"

# Když databáze ještě neexistuje, vytvoří se ze souborů schema.sql a data.sql
databaze.vytvor_databazi()

# Jak jde řadit katalog. Uživatel si vybere slovo vlevo, do SQL se dá text vpravo.
RAZENI = {
    "nazev": "nazev",
    "nejlevnejsi": "cena_kc ASC",
    "nejdrazsi": "cena_kc DESC",
}

# Kdy se produkt používá (stejné hodnoty jako v databázi)
POUZITI = ["ráno", "večer", "ráno i večer"]

# Složka s obrázky produktů
SLOZKA_OBRAZKU = os.path.join(app.static_folder, "obrazky")


# =====================================================================
#  POMOCNÉ FUNKCE
#  Krátké funkce, aby se zbytek kódu dal číst skoro jako česká věta.
# =====================================================================

def text_z_formulare(nazev):
    """Vrátí text, který uživatel napsal do políčka formuláře."""
    return request.form.get(nazev, "").strip()


def cislo_z_formulare(nazev):
    """Vrátí číslo z políčka formuláře. Když tam není číslo, vrátí None (= nic)."""
    return request.form.get(nazev, type=int)


def cislo_z_adresy(nazev):
    """Vrátí číslo z adresy stránky. Z /katalog?kategorie=2 vrátí 2."""
    return request.args.get(nazev, type=int)


def chyba(hlaska, adresa):
    """Ukáže červenou hlášku a pošle uživatele na danou adresu."""
    flash(hlaska, "chyba")
    return redirect(adresa)


def hotovo(hlaska, adresa):
    """Ukáže zelenou hlášku a pošle uživatele na danou adresu."""
    flash(hlaska, "ok")
    return redirect(adresa)


def je_prihlaseny():
    """Je někdo přihlášený? (ano = True, ne = False)"""
    return "uzivatel_id" in session


def je_admin():
    """Je přihlášený administrátor?"""
    return session.get("je_admin") == 1


def polozky_kosiku():
    """
    Vrátí obsah košíku a celkovou cenu.
    Košík si pamatujeme v session jako { číslo produktu: počet kusů },
    například {"3": 2} = produkt číslo 3, dva kusy.
    Název a cenu každého produktu načteme z databáze.
    """
    kosik = session.get("kosik", {})
    polozky = []
    celkem = 0

    for produkt_id in kosik:
        produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ?", [produkt_id])
        if produkt is None:
            continue   # produkt mezitím někdo smazal → přeskočíme ho

        mnozstvi = kosik[produkt_id]
        cena = produkt["cena_kc"] * mnozstvi
        polozky.append({"produkt": produkt, "mnozstvi": mnozstvi, "cena": cena})
        celkem = celkem + cena

    return polozky, celkem


# =====================================================================
#  OBCHOD
# =====================================================================

@app.route("/")
def uvod():
    """Úvodní stránka: fotky všech produktů."""
    produkty = databaze.nacti_vse("SELECT id, nazev, obrazek FROM produkt WHERE je_aktivni = 1")
    return render_template("uvod.html", produkty=produkty)


@app.route("/katalog")
def katalog():
    """Katalog: filtr podle kategorie, hledání a řazení."""
    # 1. Co si uživatel vybral (je to v adrese, např. /katalog?kategorie=2&hledat=krém)
    kategorie_id = cislo_z_adresy("kategorie")
    hledat = request.args.get("hledat", "").strip()
    razeni = request.args.get("razeni", "nazev")
    if razeni not in RAZENI:
        razeni = "nazev"

    # 2. Poskládáme SQL dotaz. Co napsal uživatel, jde do SQL jen přes otazník ?
    sql = "SELECT * FROM produkt WHERE je_aktivni = 1"
    hodnoty = []

    if kategorie_id:
        # jen produkty z vybrané kategorie (vnořený dotaz)
        sql = sql + " AND id IN (SELECT produkt_id FROM produkt_kategorie WHERE kategorie_id = ?)"
        hodnoty.append(kategorie_id)

    if hledat:
        # hledaný text kdekoli v názvu, popisu nebo hlavní složce
        sql = sql + " AND (nazev LIKE ? OR popis LIKE ? OR hlavni_slozka LIKE ?)"
        vzor = "%" + hledat + "%"
        hodnoty = hodnoty + [vzor, vzor, vzor]

    sql = sql + " ORDER BY " + RAZENI[razeni]

    # 3. Načteme produkty a kategorie a ukážeme stránku
    produkty = databaze.nacti_vse(sql, hodnoty)
    kategorie = databaze.nacti_vse("SELECT * FROM kategorie ORDER BY id")
    return render_template("katalog.html", produkty=produkty, kategorie=kategorie,
                           kategorie_id=kategorie_id, hledat=hledat, razeni=razeni)


@app.route("/produkt/<int:produkt_id>")
def detail_produktu(produkt_id):
    """Detail jednoho produktu. Číslo produktu je v adrese, např. /produkt/3"""
    # 1. Najdeme produkt. Když není, ukáže se stránka "nenalezeno" (chyba 404).
    produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ? AND je_aktivni = 1", [produkt_id])
    if produkt is None:
        abort(404)

    # 2. Do jakých kategorií patří (JOIN přes vazební tabulku produkt_kategorie)
    kategorie = databaze.nacti_vse("""
        SELECT k.id, k.nazev FROM kategorie k
        JOIN produkt_kategorie pk ON pk.kategorie_id = k.id
        WHERE pk.produkt_id = ?
        ORDER BY k.id
    """, [produkt_id])

    # 3. Podobné produkty = jiné produkty ze stejných kategorií
    podobne = databaze.nacti_vse("""
        SELECT DISTINCT p.id, p.nazev, p.obrazek FROM produkt p
        JOIN produkt_kategorie pk ON pk.produkt_id = p.id
        WHERE pk.kategorie_id IN (SELECT kategorie_id FROM produkt_kategorie WHERE produkt_id = ?)
          AND p.id <> ? AND p.je_aktivni = 1
        LIMIT 4
    """, [produkt_id, produkt_id])

    # 4. Způsoby dopravy a jejich ceny
    zpusoby_dopravy = databaze.nacti_vse("SELECT * FROM zpusob_dopravy ORDER BY cena_kc")

    return render_template("produkt.html", produkt=produkt, kategorie=kategorie,
                           podobne=podobne, zpusoby_dopravy=zpusoby_dopravy)


@app.route("/doprava")
def doprava():
    """Stránka Doprava a platba."""
    zpusoby_dopravy = databaze.nacti_vse("SELECT * FROM zpusob_dopravy ORDER BY cena_kc")
    return render_template("doprava.html", zpusoby_dopravy=zpusoby_dopravy)


@app.route("/o-projektu")
def o_projektu():
    """Stránka O projektu: autor, technologie a diagramy."""
    return render_template("o_projektu.html")


# =====================================================================
#  ÚČET (registrace, přihlášení, odhlášení)
#
#  Formuláře fungují vždycky stejně:
#    GET  = uživatel stránku otevřel → ukážeme formulář
#    POST = uživatel formulář odeslal → zkontrolujeme ho a uložíme
# =====================================================================

@app.route("/registrace", methods=["GET", "POST"])
def registrace():
    """Registrace nového zákazníka."""
    if request.method == "GET":
        return render_template("registrace.html")

    # 1. Co uživatel vyplnil
    jmeno = text_z_formulare("jmeno")
    prijmeni = text_z_formulare("prijmeni")
    email = text_z_formulare("email").lower()
    heslo = text_z_formulare("heslo")
    heslo2 = text_z_formulare("heslo2")

    # 2. Kontroly. Při první chybě ukážeme hlášku a vrátíme ho na formulář.
    if jmeno == "" or prijmeni == "":
        return chyba("Vyplň jméno i příjmení.", "/registrace")
    if "@" not in email or "." not in email:
        return chyba("Zadej platný e-mail.", "/registrace")
    if len(heslo) < 6:
        return chyba("Heslo musí mít aspoň 6 znaků.", "/registrace")
    if heslo != heslo2:
        return chyba("Hesla se neshodují.", "/registrace")
    if databaze.nacti_jeden("SELECT id FROM uzivatel WHERE email = ?", [email]):
        return chyba("Účet s tímhle e-mailem už existuje.", "/registrace")

    # 3. Uložíme uživatele. Heslo jen jako hash (otisk), nikdy čitelně.
    heslo_hash = generate_password_hash(heslo, method="pbkdf2:sha256")
    novy_id = databaze.zapis(
        "INSERT INTO uzivatel (jmeno, prijmeni, email, heslo_hash) VALUES (?, ?, ?, ?)",
        [jmeno, prijmeni, email, heslo_hash],
    )

    # 4. Rovnou ho přihlásíme (zapamatujeme si ho v session)
    session["uzivatel_id"] = novy_id
    session["jmeno"] = jmeno
    session["je_admin"] = 0
    return hotovo("Účet je vytvořený. Vítej, " + jmeno + "!", "/")


@app.route("/prihlaseni", methods=["GET", "POST"])
def prihlaseni():
    """Přihlášení e-mailem a heslem."""
    if request.method == "GET":
        return render_template("prihlaseni.html")

    # 1. Najdeme uživatele podle e-mailu
    email = text_z_formulare("email").lower()
    heslo = text_z_formulare("heslo")
    uzivatel = databaze.nacti_jeden("SELECT * FROM uzivatel WHERE email = ?", [email])

    # 2. Porovnáme zadané heslo s uloženým otiskem
    if uzivatel is None or not check_password_hash(uzivatel["heslo_hash"], heslo):
        return chyba("Špatný e-mail nebo heslo.", "/prihlaseni")

    # 3. Zapamatujeme si, kdo je přihlášený
    session["uzivatel_id"] = uzivatel["id"]
    session["jmeno"] = uzivatel["jmeno"]
    session["je_admin"] = uzivatel["je_admin"]

    # 4. Má něco v košíku? Pošleme ho do košíku, jinak na úvod.
    if session.get("kosik"):
        return hotovo("Vítej zpět, " + uzivatel["jmeno"] + "!", "/kosik")
    return hotovo("Vítej zpět, " + uzivatel["jmeno"] + "!", "/")


@app.route("/odhlaseni")
def odhlaseni():
    """Odhlášení: session se vymaže (přihlášení i košík)."""
    session.clear()
    return hotovo("Odhlášení proběhlo.", "/")


# =====================================================================
#  KOŠÍK
#  Košík není v databázi, ale v session (paměť v prohlížeči).
# =====================================================================

@app.route("/kosik")
def kosik():
    """Stránka košíku."""
    polozky, celkem = polozky_kosiku()
    return render_template("kosik.html", polozky=polozky, celkem=celkem)


@app.route("/kosik/pridat", methods=["POST"])
def kosik_pridat():
    """Přidá produkt do košíku (tlačítko "Do košíku" na detailu produktu)."""
    # 1. Který produkt a kolik kusů
    produkt_id = cislo_z_formulare("produkt_id")
    mnozstvi = cislo_z_formulare("mnozstvi")

    produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ? AND je_aktivni = 1", [produkt_id])
    if produkt is None:
        return chyba("Tenhle produkt neexistuje.", "/katalog")

    # 2. Kolik kusů už v košíku je
    kosik = session.get("kosik", {})
    klic = str(produkt_id)                 # v session musí být číslo produktu jako text
    uz_v_kosiku = kosik.get(klic, 0)
    zpet = "/produkt/" + str(produkt_id)   # při chybě vrátíme uživatele na detail produktu

    # 3. Kontroly
    if mnozstvi is None or mnozstvi < 1:
        return chyba("Počet kusů musí být aspoň 1.", zpet)
    if uz_v_kosiku + mnozstvi > produkt["sklad"]:
        return chyba("Tolik kusů nemáme. Na skladě je " + str(produkt["sklad"]) + " ks.", zpet)

    # 4. Uložíme do košíku
    kosik[klic] = uz_v_kosiku + mnozstvi
    session["kosik"] = kosik
    return hotovo(produkt["nazev"] + " je v košíku.", "/kosik")


@app.route("/kosik/zmenit", methods=["POST"])
def kosik_zmenit():
    """Změní počet kusů produktu v košíku."""
    produkt_id = cislo_z_formulare("produkt_id")
    mnozstvi = cislo_z_formulare("mnozstvi")
    kosik = session.get("kosik", {})
    klic = str(produkt_id)
    produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ?", [produkt_id])

    if klic not in kosik or produkt is None:
        return chyba("Tenhle produkt v košíku není.", "/kosik")
    if mnozstvi is None or mnozstvi < 1:
        return chyba("Počet kusů musí být aspoň 1. Pro odebrání klikni na Odebrat.", "/kosik")
    if mnozstvi > produkt["sklad"]:
        return chyba("Tolik kusů nemáme. Na skladě je " + str(produkt["sklad"]) + " ks.", "/kosik")

    kosik[klic] = mnozstvi
    session["kosik"] = kosik
    return hotovo("Počet kusů je změněný.", "/kosik")


@app.route("/kosik/odebrat", methods=["POST"])
def kosik_odebrat():
    """Odebere produkt z košíku."""
    klic = text_z_formulare("produkt_id")
    kosik = session.get("kosik", {})

    if klic in kosik:
        del kosik[klic]           # smaže produkt ze slovníku
        session["kosik"] = kosik
        return hotovo("Produkt je odebraný z košíku.", "/kosik")
    return redirect("/kosik")


# =====================================================================
#  OBJEDNÁVKA
# =====================================================================

@app.route("/objednat", methods=["GET", "POST"])
def objednat():
    """Dokončení objednávky: adresa, doprava, platba."""
    # 1. Objednávat může jen přihlášený zákazník s něčím v košíku
    if not je_prihlaseny():
        return chyba("Pro objednání se nejdřív přihlas.", "/prihlaseni")

    polozky, celkem = polozky_kosiku()
    if len(polozky) == 0:
        return chyba("Košík je prázdný.", "/katalog")

    # 2. GET = ukážeme formulář
    if request.method == "GET":
        zpusoby_dopravy = databaze.nacti_vse("SELECT * FROM zpusob_dopravy ORDER BY cena_kc")
        return render_template("objednat.html", polozky=polozky, celkem=celkem, zpusoby_dopravy=zpusoby_dopravy)

    # 3. POST = zkontrolujeme, co vyplnil
    adresa = text_z_formulare("adresa")
    doprava_id = cislo_z_formulare("doprava_id")
    platba = text_z_formulare("platba")

    if len(adresa) < 10:
        return chyba("Vyplň celou adresu (jméno, ulice, PSČ a město).", "/objednat")
    if doprava_id is None:
        return chyba("Vyber způsob dopravy.", "/objednat")
    if platba not in ["dobirka", "prevod"]:
        return chyba("Vyber způsob platby.", "/objednat")

    # 4. Uložíme objednávku (jedna transakce, viz databaze.py)
    try:
        cislo = databaze.vytvor_objednavku(session["uzivatel_id"], session["kosik"], doprava_id, platba, adresa)
    except ValueError as problem:
        # třeba málo kusů na skladě → neuložilo se nic
        return chyba(str(problem), "/kosik")

    # 5. Hotovo: vysypeme košík a ukážeme objednávku
    session["kosik"] = {}
    return hotovo("Děkujeme! Objednávka je přijatá.", "/objednavka/" + str(cislo))


@app.route("/moje-objednavky")
def moje_objednavky():
    """Seznam objednávek přihlášeného zákazníka."""
    if not je_prihlaseny():
        return chyba("Nejdřív se přihlas.", "/prihlaseni")

    # Čteme z pohledu v_objednavka_prehled (je v schema.sql), ten rovnou spočítá cenu
    objednavky = databaze.nacti_vse(
        "SELECT * FROM v_objednavka_prehled WHERE uzivatel_id = ? ORDER BY vytvoreno DESC",
        [session["uzivatel_id"]],
    )
    return render_template("moje_objednavky.html", objednavky=objednavky)


@app.route("/objednavka/<int:objednavka_id>")
def detail_objednavky(objednavka_id):
    """Detail jedné objednávky."""
    if not je_prihlaseny():
        return chyba("Nejdřív se přihlas.", "/prihlaseni")

    # Podmínka "uzivatel_id = ?" zajistí, že nikdo neuvidí cizí objednávku
    objednavka = databaze.nacti_jeden(
        "SELECT * FROM v_objednavka_prehled WHERE objednavka_id = ? AND uzivatel_id = ?",
        [objednavka_id, session["uzivatel_id"]],
    )
    if objednavka is None:
        abort(404)

    polozky = databaze.nacti_vse("""
        SELECT p.nazev, p.obrazek, po.mnozstvi, po.cena_za_kus_kc,
               po.mnozstvi * po.cena_za_kus_kc AS celkem_kc
        FROM polozka_objednavky po
        JOIN produkt p ON p.id = po.produkt_id
        WHERE po.objednavka_id = ?
    """, [objednavka_id])
    return render_template("objednavka.html", objednavka=objednavka, polozky=polozky)


# =====================================================================
#  ADMINISTRACE
#  Každá stránka začíná kontrolou: kdo není admin, dostane chybu 403.
# =====================================================================

@app.route("/admin")
def admin_prehled():
    """Přehled obchodu a statistiky."""
    if not je_admin():
        abort(403)

    # Souhrn (bez zrušených objednávek = stav 4)
    souhrn = databaze.nacti_jeden("""
        SELECT COUNT(*) AS pocet, SUM(celkem_kc) AS trzby, ROUND(AVG(celkem_kc)) AS prumer
        FROM v_objednavka_prehled
        WHERE stav_id <> 4
    """)

    # Statistika 1: kolik vydělala která kategorie
    trzby_kategorie = databaze.nacti_vse("""
        SELECT k.nazev, SUM(po.mnozstvi * po.cena_za_kus_kc) AS trzba
        FROM polozka_objednavky po
        JOIN objednavka o         ON o.id = po.objednavka_id
        JOIN produkt_kategorie pk ON pk.produkt_id = po.produkt_id
        JOIN kategorie k          ON k.id = pk.kategorie_id
        WHERE o.stav_id <> 4
        GROUP BY k.id
        ORDER BY trzba DESC
    """)

    # Statistika 2: co se prodává nejvíc
    nejprodavanejsi = databaze.nacti_vse("""
        SELECT p.nazev, SUM(po.mnozstvi) AS kusu
        FROM polozka_objednavky po
        JOIN produkt p    ON p.id = po.produkt_id
        JOIN objednavka o ON o.id = po.objednavka_id
        WHERE o.stav_id <> 4
        GROUP BY p.id
        ORDER BY kusu DESC
        LIMIT 5
    """)

    return render_template("admin_prehled.html", souhrn=souhrn,
                           trzby_kategorie=trzby_kategorie, nejprodavanejsi=nejprodavanejsi)


@app.route("/admin/produkty")
def admin_produkty():
    """Seznam všech produktů (i skrytých)."""
    if not je_admin():
        abort(403)
    produkty = databaze.nacti_vse("SELECT * FROM produkt ORDER BY id")
    return render_template("admin_produkty.html", produkty=produkty)


def uloz_formular_produktu(produkt_id):
    """
    Přečte formulář produktu, zkontroluje ho a uloží.
    produkt_id = None znamená nový produkt.
    Vrátí text chyby, nebo None, když se všechno povedlo.
    """
    # 1. Co admin vyplnil
    udaje = {
        "nazev": text_z_formulare("nazev"),
        "popis": text_z_formulare("popis"),
        "cena_kc": cislo_z_formulare("cena_kc"),
        "sklad": cislo_z_formulare("sklad"),
        "objem_ml": cislo_z_formulare("objem_ml"),
        "hlavni_slozka": text_z_formulare("hlavni_slozka"),
        "pouziti": text_z_formulare("pouziti"),
        "obrazek": text_z_formulare("obrazek"),
        "je_aktivni": 1 if request.form.get("je_aktivni") else 0,   # zaškrtávátko
    }
    kategorie = request.form.getlist("kategorie")   # všechny zaškrtnuté kategorie

    # 2. Kontroly
    if udaje["nazev"] == "":
        return "Vyplň název."
    if udaje["cena_kc"] is None or udaje["cena_kc"] < 0 or udaje["cena_kc"] > 1000000:
        return "Cena musí být číslo od 0 do 1 000 000."
    if udaje["sklad"] is None or udaje["sklad"] < 0 or udaje["sklad"] > 100000:
        return "Sklad musí být číslo od 0 do 100 000."
    if udaje["objem_ml"] is None or udaje["objem_ml"] < 1 or udaje["objem_ml"] > 10000:
        return "Objem musí být číslo od 1 do 10 000 ml."
    if udaje["pouziti"] not in POUZITI:
        return "Vyber, kdy se produkt používá."
    if udaje["obrazek"] not in os.listdir(SLOZKA_OBRAZKU):
        return "Vyber obrázek."
    if len(kategorie) == 0:
        return "Vyber aspoň jednu kategorii."

    # 3. Uložení. Když už produkt se stejným názvem existuje, databáze to odmítne (UNIQUE).
    try:
        databaze.uloz_produkt(produkt_id, udaje, kategorie)
    except sqlite3.IntegrityError:
        return "Produkt nejde uložit. Nejspíš už existuje produkt se stejným názvem."
    return None


@app.route("/admin/produkt/novy", methods=["GET", "POST"])
def admin_novy_produkt():
    """Formulář pro nový produkt."""
    if not je_admin():
        abort(403)

    if request.method == "POST":
        problem = uloz_formular_produktu(None)
        if problem is None:
            return hotovo("Produkt je uložený.", "/admin/produkty")
        flash(problem, "chyba")

    # Prázdný formulář
    produkt = {"nazev": "", "popis": "", "cena_kc": "", "sklad": 0, "objem_ml": "", "hlavni_slozka": "",
               "pouziti": "ráno i večer", "obrazek": "bez_obrazku.svg", "je_aktivni": 1}
    return render_template("admin_produkt.html", produkt=produkt, vybrane_kategorie=[],
                           kategorie=databaze.nacti_vse("SELECT * FROM kategorie ORDER BY id"),
                           obrazky=sorted(os.listdir(SLOZKA_OBRAZKU)), pouziti=POUZITI)


@app.route("/admin/produkt/<int:produkt_id>", methods=["GET", "POST"])
def admin_upravit_produkt(produkt_id):
    """Formulář pro úpravu existujícího produktu."""
    if not je_admin():
        abort(403)

    produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ?", [produkt_id])
    if produkt is None:
        abort(404)

    if request.method == "POST":
        problem = uloz_formular_produktu(produkt_id)
        if problem is None:
            return hotovo("Produkt je uložený.", "/admin/produkty")
        flash(problem, "chyba")

    # Čísla kategorií, do kterých produkt patří (aby byly ve formuláři zaškrtnuté)
    vybrane_kategorie = []
    for radek in databaze.nacti_vse("SELECT kategorie_id FROM produkt_kategorie WHERE produkt_id = ?", [produkt_id]):
        vybrane_kategorie.append(radek["kategorie_id"])

    return render_template("admin_produkt.html", produkt=produkt, vybrane_kategorie=vybrane_kategorie,
                           kategorie=databaze.nacti_vse("SELECT * FROM kategorie ORDER BY id"),
                           obrazky=sorted(os.listdir(SLOZKA_OBRAZKU)), pouziti=POUZITI)


@app.route("/admin/produkt/<int:produkt_id>/viditelnost", methods=["POST"])
def admin_prepnout_viditelnost(produkt_id):
    """Skryje produkt z obchodu, nebo ho zase ukáže (1 → 0, 0 → 1)."""
    if not je_admin():
        abort(403)
    databaze.zapis("UPDATE produkt SET je_aktivni = 1 - je_aktivni WHERE id = ?", [produkt_id])
    return redirect("/admin/produkty")


@app.route("/admin/produkt/<int:produkt_id>/smazat", methods=["POST"])
def admin_smazat_produkt(produkt_id):
    """Smaže produkt. Když ho už někdo koupil, databáze to nedovolí (ON DELETE RESTRICT)."""
    if not je_admin():
        abort(403)
    try:
        databaze.zapis("DELETE FROM produkt WHERE id = ?", [produkt_id])
    except sqlite3.IntegrityError:
        return chyba("Tenhle produkt už někdo koupil, takže smazat nejde. Můžeš ho skrýt.", "/admin/produkty")
    return hotovo("Produkt je smazaný.", "/admin/produkty")


@app.route("/admin/objednavky")
def admin_objednavky():
    """Všechny objednávky a změna jejich stavu."""
    if not je_admin():
        abort(403)

    objednavky = databaze.nacti_vse("SELECT * FROM v_objednavka_prehled ORDER BY vytvoreno DESC")

    # Názvy stavů: {1: "nová", 2: "zaplacená", 3: "odeslaná", 4: "zrušená"}
    stavy = {}
    for radek in databaze.nacti_vse("SELECT * FROM stav_objednavky"):
        stavy[radek["id"]] = radek["nazev"]

    return render_template("admin_objednavky.html", objednavky=objednavky, stavy=stavy,
                           povolene_zmeny=databaze.POVOLENE_ZMENY_STAVU)


@app.route("/admin/objednavka/<int:objednavka_id>/stav", methods=["POST"])
def admin_zmenit_stav(objednavka_id):
    """Změní stav objednávky. Při zrušení se zboží vrátí na sklad (databaze.py)."""
    if not je_admin():
        abort(403)
    try:
        databaze.zmen_stav_objednavky(objednavka_id, cislo_z_formulare("stav_id"))
    except ValueError as problem:
        return chyba(str(problem), "/admin/objednavky")
    return hotovo("Stav objednávky č. " + str(objednavka_id) + " je změněný.", "/admin/objednavky")


# =====================================================================
#  CHYBOVÉ STRÁNKY – web nespadne, ale ukáže srozumitelnou hlášku
# =====================================================================

@app.errorhandler(403)
def zakazano(e):
    """Chyba 403: sem nemáš přístup (např. zákazník v administraci)."""
    return render_template("chyba.html", nadpis="Sem nemáš přístup",
                           text="Tahle stránka je jen pro administrátory."), 403


@app.errorhandler(404)
def nenalezeno(e):
    """Chyba 404: stránka nebo produkt neexistuje."""
    return render_template("chyba.html", nadpis="Tuhle stránku jsme nenašli",
                           text="Možná je v adrese překlep, nebo produkt s tímhle číslem neexistuje."), 404


@app.errorhandler(OverflowError)
def obri_cislo(e):
    """Někdo dal do adresy obří číslo (např. /produkt/99999999999999999999). Bereme to jako 404."""
    return nenalezeno(e)


# =====================================================================
#  SPUŠTĚNÍ – tahle část se spustí jen příkazem "python app.py"
# =====================================================================
if __name__ == "__main__":
    # debug=True → po uložení souboru se web sám restartuje
    # port=8000  → adresa http://127.0.0.1:8000 (port 5000 na Macu zabírá AirPlay)
    app.run(debug=True, port=8000)
