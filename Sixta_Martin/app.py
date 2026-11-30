"""
Hebká – e-shop s pleťovou kosmetikou
Spuštění: python app.py   →   otevři http://127.0.0.1:8000

Jak to funguje:
  1. prohlížeč chce nějakou adresu, např. /katalog
  2. Flask zavolá funkci, která má nad sebou @app.route("/katalog")
  3. funkce si vezme data z databáze (soubor databaze.py)
  4. pošle je do HTML šablony (složka templates/) a stránka jde zpátky do prohlížeče
"""

import os
import sqlite3

from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash

import databaze

app = Flask(__name__)

# Klíč, kterým se podepisuje session (košík a přihlášení), aby ji nikdo nepřepsal
app.secret_key = "hebka-skolni-projekt-2026"

# Když databáze ještě neexistuje, vytvoří se
databaze.vytvor_databazi()

# Možnosti řazení v katalogu. ORDER BY nejde dát jako otazník,
# proto se vybírá jen z tohohle pevného seznamu.
RAZENI = {
    "nazev": "nazev",
    "nejlevnejsi": "cena_kc ASC",
    "nejdrazsi": "cena_kc DESC",
}

# Kdy se produkt používá (stejné hodnoty jako CHECK v schema.sql)
POUZITI = ["ráno", "večer", "ráno i večer"]

# Složka s obrázky produktů
SLOZKA_OBRAZKU = os.path.join(app.static_folder, "obrazky")


# =====================================================================
#  POMOCNÉ FUNKCE
# =====================================================================

def je_admin():
    """Vrátí True, když je přihlášený administrátor."""
    return session.get("je_admin") == 1


def polozky_kosiku():
    """
    Košík je v session jako slovník {číslo produktu: počet kusů}, např. {"3": 2}.
    Funkce ke každému produktu načte z databáze název a cenu
    a vrátí seznam položek a celkovou cenu.
    """
    kosik = session.get("kosik", {})
    polozky = []
    celkem = 0
    for produkt_id in kosik:
        produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ?", [produkt_id])
        if produkt is None:
            continue   # produkt mezitím někdo smazal, přeskočíme ho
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
    """Úvodní stránka: jen fotky produktů."""
    produkty = databaze.nacti_vse("SELECT id, nazev, obrazek FROM produkt WHERE je_aktivni = 1")
    return render_template("uvod.html", produkty=produkty)


@app.route("/katalog")
def katalog():
    """Katalog s filtrem podle kategorie, hledáním a řazením."""
    # Hodnoty z adresy, např. /katalog?kategorie=2&hledat=krém&razeni=nejlevnejsi
    kategorie_id = request.args.get("kategorie", type=int)
    hledat = request.args.get("hledat", "").strip()
    razeni = request.args.get("razeni", "nazev")
    if razeni not in RAZENI:
        razeni = "nazev"

    # SQL skládám po kouscích. Co napsal uživatel, jde jen přes otazníky.
    sql = "SELECT * FROM produkt WHERE je_aktivni = 1"
    hodnoty = []

    if kategorie_id:
        sql = sql + " AND id IN (SELECT produkt_id FROM produkt_kategorie WHERE kategorie_id = ?)"
        hodnoty.append(kategorie_id)

    if hledat:
        sql = sql + " AND (nazev LIKE ? OR popis LIKE ? OR hlavni_slozka LIKE ?)"
        vzor = "%" + hledat + "%"
        hodnoty = hodnoty + [vzor, vzor, vzor]

    sql = sql + " ORDER BY " + RAZENI[razeni]

    produkty = databaze.nacti_vse(sql, hodnoty)
    kategorie = databaze.nacti_vse("SELECT * FROM kategorie ORDER BY id")
    return render_template("katalog.html", produkty=produkty, kategorie=kategorie,
                           kategorie_id=kategorie_id, hledat=hledat, razeni=razeni)


@app.route("/produkt/<int:produkt_id>")
def detail_produktu(produkt_id):
    """Detail jednoho produktu, např. /produkt/3"""
    produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ? AND je_aktivni = 1", [produkt_id])
    if produkt is None:
        abort(404)   # takový produkt není → stránka "nenalezeno"

    # Kategorie produktu (JOIN přes vazební tabulku produkt_kategorie)
    kategorie = databaze.nacti_vse("""
        SELECT k.id, k.nazev FROM kategorie k
        JOIN produkt_kategorie pk ON pk.kategorie_id = k.id
        WHERE pk.produkt_id = ?
        ORDER BY k.id
    """, [produkt_id])

    # Podobné produkty = jiné produkty ze stejných kategorií (vnořený dotaz)
    podobne = databaze.nacti_vse("""
        SELECT DISTINCT p.id, p.nazev, p.obrazek FROM produkt p
        JOIN produkt_kategorie pk ON pk.produkt_id = p.id
        WHERE pk.kategorie_id IN (SELECT kategorie_id FROM produkt_kategorie WHERE produkt_id = ?)
          AND p.id <> ? AND p.je_aktivni = 1
        LIMIT 4
    """, [produkt_id, produkt_id])

    zpusoby_dopravy = databaze.nacti_vse("SELECT * FROM zpusob_dopravy ORDER BY cena_kc")

    return render_template("produkt.html", produkt=produkt, kategorie=kategorie,
                           podobne=podobne, zpusoby_dopravy=zpusoby_dopravy)


@app.route("/doprava")
def doprava():
    """Doprava a platba."""
    zpusoby_dopravy = databaze.nacti_vse("SELECT * FROM zpusob_dopravy ORDER BY cena_kc")
    return render_template("doprava.html", zpusoby_dopravy=zpusoby_dopravy)


@app.route("/o-projektu")
def o_projektu():
    """Autor, technologie a ER diagram."""
    return render_template("o_projektu.html")


# =====================================================================
#  ÚČET
#  Vzor u formulářů: GET = ukázat formulář, POST = zpracovat ho.
#  Když je ve formuláři chyba: hláška (flash) a zpátky na formulář.
# =====================================================================

@app.route("/registrace", methods=["GET", "POST"])
def registrace():
    if request.method == "GET":
        return render_template("registrace.html")

    jmeno = request.form.get("jmeno", "").strip()
    prijmeni = request.form.get("prijmeni", "").strip()
    email = request.form.get("email", "").strip().lower()
    heslo = request.form.get("heslo", "")
    heslo2 = request.form.get("heslo2", "")

    if jmeno == "" or prijmeni == "":
        flash("Vyplň jméno i příjmení.", "chyba")
        return redirect(url_for("registrace"))
    if "@" not in email or "." not in email:
        flash("Zadej platný e-mail.", "chyba")
        return redirect(url_for("registrace"))
    if len(heslo) < 6:
        flash("Heslo musí mít aspoň 6 znaků.", "chyba")
        return redirect(url_for("registrace"))
    if heslo != heslo2:
        flash("Hesla se neshodují.", "chyba")
        return redirect(url_for("registrace"))
    if databaze.nacti_jeden("SELECT id FROM uzivatel WHERE email = ?", [email]):
        flash("Účet s tímhle e-mailem už existuje.", "chyba")
        return redirect(url_for("registrace"))

    # Heslo se ukládá jen jako hash (otisk), nikdy čitelně
    heslo_hash = generate_password_hash(heslo, method="pbkdf2:sha256")
    novy_id = databaze.zapis(
        "INSERT INTO uzivatel (jmeno, prijmeni, email, heslo_hash) VALUES (?, ?, ?, ?)",
        [jmeno, prijmeni, email, heslo_hash],
    )

    # Rovnou přihlásit
    session["uzivatel_id"] = novy_id
    session["jmeno"] = jmeno
    session["je_admin"] = 0
    flash("Účet je vytvořený. Vítej, " + jmeno + "!", "ok")
    return redirect(url_for("uvod"))


@app.route("/prihlaseni", methods=["GET", "POST"])
def prihlaseni():
    if request.method == "GET":
        return render_template("prihlaseni.html")

    email = request.form.get("email", "").strip().lower()
    heslo = request.form.get("heslo", "")
    uzivatel = databaze.nacti_jeden("SELECT * FROM uzivatel WHERE email = ?", [email])

    # check_password_hash porovná zadané heslo s uloženým otiskem
    if uzivatel is None or not check_password_hash(uzivatel["heslo_hash"], heslo):
        flash("Špatný e-mail nebo heslo.", "chyba")
        return redirect(url_for("prihlaseni"))

    # Do session si zapamatuju, kdo je přihlášený
    session["uzivatel_id"] = uzivatel["id"]
    session["jmeno"] = uzivatel["jmeno"]
    session["je_admin"] = uzivatel["je_admin"]
    flash("Vítej zpět, " + uzivatel["jmeno"] + "!", "ok")

    if session.get("kosik"):
        return redirect(url_for("kosik"))   # má něco v košíku → rovnou do košíku
    return redirect(url_for("uvod"))


@app.route("/odhlaseni")
def odhlaseni():
    session.clear()   # zapomene přihlášení i košík
    flash("Odhlášení proběhlo.", "ok")
    return redirect(url_for("uvod"))


# =====================================================================
#  KOŠÍK  (je v session, ne v databázi)
# =====================================================================

@app.route("/kosik")
def kosik():
    polozky, celkem = polozky_kosiku()
    return render_template("kosik.html", polozky=polozky, celkem=celkem)


@app.route("/kosik/pridat", methods=["POST"])
def kosik_pridat():
    produkt_id = request.form.get("produkt_id", type=int)
    mnozstvi = request.form.get("mnozstvi", type=int)   # když tam není číslo → None

    produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ? AND je_aktivni = 1", [produkt_id])
    if produkt is None:
        flash("Tenhle produkt neexistuje.", "chyba")
        return redirect(url_for("katalog"))

    kosik = session.get("kosik", {})
    klic = str(produkt_id)
    uz_v_kosiku = kosik.get(klic, 0)

    if mnozstvi is None or mnozstvi < 1:
        flash("Počet kusů musí být aspoň 1.", "chyba")
        return redirect(url_for("detail_produktu", produkt_id=produkt_id))
    if uz_v_kosiku + mnozstvi > produkt["sklad"]:
        flash("Tolik kusů nemáme. Na skladě je " + str(produkt["sklad"]) + " ks.", "chyba")
        return redirect(url_for("detail_produktu", produkt_id=produkt_id))

    kosik[klic] = uz_v_kosiku + mnozstvi
    session["kosik"] = kosik
    flash(produkt["nazev"] + " je v košíku.", "ok")
    return redirect(url_for("kosik"))


@app.route("/kosik/zmenit", methods=["POST"])
def kosik_zmenit():
    produkt_id = request.form.get("produkt_id", type=int)
    mnozstvi = request.form.get("mnozstvi", type=int)
    kosik = session.get("kosik", {})
    klic = str(produkt_id)
    produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ?", [produkt_id])

    if klic not in kosik or produkt is None:
        flash("Tenhle produkt v košíku není.", "chyba")
        return redirect(url_for("kosik"))
    if mnozstvi is None or mnozstvi < 1:
        flash("Počet kusů musí být aspoň 1. Pro odebrání klikni na Odebrat.", "chyba")
        return redirect(url_for("kosik"))
    if mnozstvi > produkt["sklad"]:
        flash("Tolik kusů nemáme. Na skladě je " + str(produkt["sklad"]) + " ks.", "chyba")
        return redirect(url_for("kosik"))

    kosik[klic] = mnozstvi
    session["kosik"] = kosik
    flash("Počet kusů je změněný.", "ok")
    return redirect(url_for("kosik"))


@app.route("/kosik/odebrat", methods=["POST"])
def kosik_odebrat():
    klic = request.form.get("produkt_id", "")
    kosik = session.get("kosik", {})
    if klic in kosik:
        del kosik[klic]
        session["kosik"] = kosik
        flash("Produkt je odebraný z košíku.", "ok")
    return redirect(url_for("kosik"))


# =====================================================================
#  OBJEDNÁVKA
# =====================================================================

@app.route("/objednat", methods=["GET", "POST"])
def objednat():
    if "uzivatel_id" not in session:
        flash("Pro objednání se nejdřív přihlas.", "chyba")
        return redirect(url_for("prihlaseni"))

    polozky, celkem = polozky_kosiku()
    if len(polozky) == 0:
        flash("Košík je prázdný.", "chyba")
        return redirect(url_for("katalog"))

    if request.method == "GET":
        zpusoby_dopravy = databaze.nacti_vse("SELECT * FROM zpusob_dopravy ORDER BY cena_kc")
        return render_template("objednat.html", polozky=polozky, celkem=celkem, zpusoby_dopravy=zpusoby_dopravy)

    adresa = request.form.get("adresa", "").strip()
    doprava_id = request.form.get("doprava_id", type=int)
    platba = request.form.get("platba", "")

    if len(adresa) < 10:
        flash("Vyplň celou adresu (jméno, ulice, PSČ a město).", "chyba")
        return redirect(url_for("objednat"))
    if doprava_id is None:
        flash("Vyber způsob dopravy.", "chyba")
        return redirect(url_for("objednat"))
    if platba not in ["dobirka", "prevod"]:
        flash("Vyber způsob platby.", "chyba")
        return redirect(url_for("objednat"))

    # Objednávka se uloží v jedné transakci (databaze.py)
    try:
        cislo = databaze.vytvor_objednavku(session["uzivatel_id"], session["kosik"], doprava_id, platba, adresa)
    except ValueError as chyba:
        flash(str(chyba), "chyba")   # třeba málo kusů na skladě → neuložilo se nic
        return redirect(url_for("kosik"))

    session["kosik"] = {}   # objednáno → vysypat košík
    flash("Děkujeme! Objednávka je přijatá.", "ok")
    return redirect(url_for("detail_objednavky", objednavka_id=cislo))


@app.route("/moje-objednavky")
def moje_objednavky():
    if "uzivatel_id" not in session:
        flash("Nejdřív se přihlas.", "chyba")
        return redirect(url_for("prihlaseni"))

    # Čte z pohledu v_objednavka_prehled (je v schema.sql)
    objednavky = databaze.nacti_vse(
        "SELECT * FROM v_objednavka_prehled WHERE uzivatel_id = ? ORDER BY vytvoreno DESC",
        [session["uzivatel_id"]],
    )
    return render_template("moje_objednavky.html", objednavky=objednavky)


@app.route("/objednavka/<int:objednavka_id>")
def detail_objednavky(objednavka_id):
    if "uzivatel_id" not in session:
        flash("Nejdřív se přihlas.", "chyba")
        return redirect(url_for("prihlaseni"))

    # uzivatel_id = ? zajistí, že nikdo neuvidí cizí objednávku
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
    if not je_admin():
        abort(403)

    # Souhrn bez zrušených objednávek (stav 4)
    souhrn = databaze.nacti_jeden("""
        SELECT COUNT(*) AS pocet, SUM(celkem_kc) AS trzby, ROUND(AVG(celkem_kc)) AS prumer
        FROM v_objednavka_prehled
        WHERE stav_id <> 4
    """)

    # Statistika 1: tržby podle kategorie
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

    # Statistika 2: nejprodávanější produkty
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
    if not je_admin():
        abort(403)
    produkty = databaze.nacti_vse("SELECT * FROM produkt ORDER BY id")
    return render_template("admin_produkty.html", produkty=produkty)


def uloz_formular_produktu(produkt_id):
    """
    Přečte formulář produktu, zkontroluje ho a uloží.
    Vrátí text chyby, nebo None, když je všechno v pořádku.
    """
    udaje = {
        "nazev": request.form.get("nazev", "").strip(),
        "popis": request.form.get("popis", "").strip(),
        "cena_kc": request.form.get("cena_kc", type=int),
        "sklad": request.form.get("sklad", type=int),
        "objem_ml": request.form.get("objem_ml", type=int),
        "hlavni_slozka": request.form.get("hlavni_slozka", "").strip(),
        "pouziti": request.form.get("pouziti", ""),
        "obrazek": request.form.get("obrazek", ""),
        "je_aktivni": 1 if request.form.get("je_aktivni") else 0,
    }
    kategorie = request.form.getlist("kategorie")   # zaškrtnuté kategorie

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

    try:
        databaze.uloz_produkt(produkt_id, udaje, kategorie)
    except sqlite3.IntegrityError:
        return "Produkt nejde uložit. Nejspíš už existuje produkt se stejným názvem."
    return None


@app.route("/admin/produkt/novy", methods=["GET", "POST"])
def admin_novy_produkt():
    if not je_admin():
        abort(403)

    if request.method == "POST":
        chyba = uloz_formular_produktu(None)
        if chyba is None:
            flash("Produkt je uložený.", "ok")
            return redirect(url_for("admin_produkty"))
        flash(chyba, "chyba")

    # Prázdný formulář pro nový produkt
    produkt = {"nazev": "", "popis": "", "cena_kc": "", "sklad": 0, "objem_ml": "", "hlavni_slozka": "",
               "pouziti": "ráno i večer", "obrazek": "bez_obrazku.svg", "je_aktivni": 1}
    return render_template("admin_produkt.html", produkt=produkt, vybrane_kategorie=[],
                           kategorie=databaze.nacti_vse("SELECT * FROM kategorie ORDER BY id"),
                           obrazky=sorted(os.listdir(SLOZKA_OBRAZKU)), pouziti=POUZITI)


@app.route("/admin/produkt/<int:produkt_id>", methods=["GET", "POST"])
def admin_upravit_produkt(produkt_id):
    if not je_admin():
        abort(403)

    produkt = databaze.nacti_jeden("SELECT * FROM produkt WHERE id = ?", [produkt_id])
    if produkt is None:
        abort(404)

    if request.method == "POST":
        chyba = uloz_formular_produktu(produkt_id)
        if chyba is None:
            flash("Produkt je uložený.", "ok")
            return redirect(url_for("admin_produkty"))
        flash(chyba, "chyba")

    # Čísla kategorií, do kterých produkt patří (aby byly zaškrtnuté)
    vybrane_kategorie = []
    for radek in databaze.nacti_vse("SELECT kategorie_id FROM produkt_kategorie WHERE produkt_id = ?", [produkt_id]):
        vybrane_kategorie.append(radek["kategorie_id"])

    return render_template("admin_produkt.html", produkt=produkt, vybrane_kategorie=vybrane_kategorie,
                           kategorie=databaze.nacti_vse("SELECT * FROM kategorie ORDER BY id"),
                           obrazky=sorted(os.listdir(SLOZKA_OBRAZKU)), pouziti=POUZITI)


@app.route("/admin/produkt/<int:produkt_id>/viditelnost", methods=["POST"])
def admin_prepnout_viditelnost(produkt_id):
    """Skryje produkt, nebo ho zase ukáže (je_aktivni 1 ↔ 0)."""
    if not je_admin():
        abort(403)
    databaze.zapis("UPDATE produkt SET je_aktivni = 1 - je_aktivni WHERE id = ?", [produkt_id])
    return redirect(url_for("admin_produkty"))


@app.route("/admin/produkt/<int:produkt_id>/smazat", methods=["POST"])
def admin_smazat_produkt(produkt_id):
    if not je_admin():
        abort(403)
    try:
        databaze.zapis("DELETE FROM produkt WHERE id = ?", [produkt_id])
        flash("Produkt je smazaný.", "ok")
    except sqlite3.IntegrityError:
        # ON DELETE RESTRICT: produkt je ve staré objednávce, databáze ho nedovolí smazat
        flash("Tenhle produkt už někdo koupil, takže smazat nejde. Můžeš ho skrýt.", "chyba")
    return redirect(url_for("admin_produkty"))


@app.route("/admin/objednavky")
def admin_objednavky():
    if not je_admin():
        abort(403)

    objednavky = databaze.nacti_vse("SELECT * FROM v_objednavka_prehled ORDER BY vytvoreno DESC")

    # Slovník {číslo stavu: název}, např. {1: "nová", 2: "zaplacená"}
    stavy = {}
    for radek in databaze.nacti_vse("SELECT * FROM stav_objednavky"):
        stavy[radek["id"]] = radek["nazev"]

    return render_template("admin_objednavky.html", objednavky=objednavky, stavy=stavy,
                           povolene_zmeny=databaze.POVOLENE_ZMENY_STAVU)


@app.route("/admin/objednavka/<int:objednavka_id>/stav", methods=["POST"])
def admin_zmenit_stav(objednavka_id):
    if not je_admin():
        abort(403)
    novy_stav = request.form.get("stav_id", type=int)
    try:
        databaze.zmen_stav_objednavky(objednavka_id, novy_stav)
        flash("Stav objednávky č. " + str(objednavka_id) + " je změněný.", "ok")
    except ValueError as chyba:
        flash(str(chyba), "chyba")
    return redirect(url_for("admin_objednavky"))


# =====================================================================
#  CHYBOVÉ STRÁNKY (aby web nespadl, ale ukázal hlášku)
# =====================================================================

@app.errorhandler(403)
def zakazano(chyba):
    return render_template("chyba.html", nadpis="Sem nemáš přístup",
                           text="Tahle stránka je jen pro administrátory."), 403


@app.errorhandler(404)
def nenalezeno(chyba):
    return render_template("chyba.html", nadpis="Tuhle stránku jsme nenašli",
                           text="Možná je v adrese překlep, nebo produkt s tímhle číslem neexistuje."), 404


@app.errorhandler(OverflowError)
def obri_cislo(chyba):
    # Obří číslo v adrese (např. /produkt/99999999999999999999) = taky "nenalezeno"
    return nenalezeno(chyba)


# Spustí se jen při "python app.py"
if __name__ == "__main__":
    # debug=True: po uložení souboru se web sám restartuje
    # port 8000: port 5000 na Macu zabírá AirPlay
    app.run(debug=True, port=8000)
