# Hlavní soubor aplikace – Flask routy, formuláře, relace a zobrazování stránek.
import os
import sqlite3
import uuid
from pathlib import Path
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename

import db_app

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'skolni-projekt-zmenit-klic')
app.config['MAX_CONTENT_LENGTH'] = 6 * 1024 * 1024  # formulář + obrázek do 5 MB

# Obrázky produktů patří do složky static/images.
OBRAZKY = Path(__file__).parent / 'static' / 'images'


def obrazek_produktu(produkt):
    # Nejdřív použijeme konkrétní soubor uložený u produktu.
    ulozeny = (produkt['obrazek'] or '').strip() if 'obrazek' in produkt.keys() else ''
    if ulozeny and Path(ulozeny).name == ulozeny and (OBRAZKY / ulozeny).is_file():
        return url_for('static', filename='images/' + ulozeny)

    # Zpětná kompatibilita se staršími produkty pojmenovanými podle ID.
    for pripona in ('jpg', 'jpeg', 'png', 'webp', 'svg'):
        nazev = f'kopacky-{produkt["id"]}.{pripona}'
        if (OBRAZKY / nazev).exists():
            return url_for('static', filename='images/' + nazev)
    return url_for('static', filename='images/placeholder.svg')


POVOLENE_OBRAZKY = {'jpg', 'jpeg', 'png', 'webp', 'gif'}
MAX_OBRAZEK_MB = 5


def povoleny_obrazek(soubor):
    return '.' in soubor and soubor.rsplit('.', 1)[1].lower() in POVOLENE_OBRAZKY


app.jinja_env.globals['obrazek_produktu'] = obrazek_produktu


@app.context_processor
def uzivatel_sablony():
    return {'prihlaseny': session.get('jmeno'), 'je_admin': session.get('role') == 'admin'}


def vyzaduje_login(f):
    @wraps(f)
    def funkce(*args, **kwargs):
        if not session.get('uid'):
            flash('Nejdřív se přihlas.')
            return redirect(url_for('prihlaseni'))
        return f(*args, **kwargs)
    return funkce


def vyzaduje_admin(f):
    @wraps(f)
    def funkce(*args, **kwargs):
        if session.get('role') != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return funkce


def cele_cislo(hodnota, vychozi=0):
    try:
        return int(hodnota)
    except (ValueError, TypeError):
        return vychozi


def kosik_data():
    return dict(session.get('kosik', {}))


@app.route('/')
def index():
    return render_template('index.html', produkty=db_app.uvodni_produkty())


@app.route('/produkty')
def produkty():
    hledat = request.args.get('hledat', '').strip()
    kategorie = cele_cislo(request.args.get('kategorie'))
    znacka = request.args.get('znacka', '').strip()
    velikost = cele_cislo(request.args.get('velikost'))
    cena_od = cele_cislo(request.args.get('cena_od'))
    cena_do = cele_cislo(request.args.get('cena_do'))
    razeni = request.args.get('razeni', 'nazev')
    skladem = request.args.get('skladem') == '1'

    seznam, kategorie_list, znacky_list, velikosti_list = db_app.katalog(
        hledat, kategorie, znacka, velikost, cena_od, cena_do, razeni, skladem
    )
    return render_template(
        'produkty.html', produkty=seznam, kategorie_list=kategorie_list,
        hledat=hledat, zvolena_kategorie=kategorie, znacky_list=znacky_list,
        zvolena_znacka=znacka, velikosti_list=velikosti_list,
        zvolena_velikost=velikost, cena_od=cena_od or '', cena_do=cena_do or '', razeni=razeni, skladem=skladem
    )


@app.route('/produkt/<int:pid>')
def detail(pid):
    produkt, velikosti = db_app.detail_produktu(pid)
    if not produkt:
        abort(404)
    return render_template('detail.html', produkt=produkt, velikosti=velikosti)


@app.route('/registrace', methods=['GET', 'POST'])
def registrace():
    if request.method == 'POST':
        jmeno = request.form.get('jmeno', '').strip()
        email = request.form.get('email', '').strip().lower()
        heslo = request.form.get('heslo', '')
        if not jmeno or '@' not in email or len(heslo) < 6:
            flash('Vyplň jméno, platný e-mail a heslo alespoň 6 znaků.')
        else:
            try:
                db_app.vytvor_uzivatele(jmeno, email, heslo)
                flash('Účet vytvořen, můžeš se přihlásit.')
                return redirect(url_for('prihlaseni'))
            except sqlite3.IntegrityError:
                flash('Tento e-mail už někdo používá.')
    return render_template('registrace.html')


@app.route('/prihlaseni', methods=['GET', 'POST'])
def prihlaseni():
    if request.method == 'POST':
        u = db_app.najdi_uzivatele(request.form.get('email', '').strip().lower())
        if not u or not check_password_hash(u['heslo'], request.form.get('heslo', '')):
            flash('Nesprávný e-mail nebo heslo.')
        else:
            kosik = kosik_data()
            session.clear()
            session.update(uid=u['id'], jmeno=u['jmeno'], role=u['role'], kosik=kosik)
            return redirect(url_for('index'))
    return render_template('prihlaseni.html')


@app.route('/odhlaseni', methods=['POST'])
def odhlaseni():
    kosik = kosik_data()
    session.clear()
    session['kosik'] = kosik
    return redirect(url_for('index'))


@app.route('/do-kosiku/<int:pid>', methods=['POST'])
def pridat_kosik(pid):
    vid = cele_cislo(request.form.get('velikost'))
    pocet = cele_cislo(request.form.get('mnozstvi'))
    zaznam = db_app.dostupny_sklad(pid, vid)
    klic = f'{pid}:{vid}'
    kosik = kosik_data()
    if not zaznam:
        flash('Neplatná velikost nebo produkt.')
    elif pocet < 1 or kosik.get(klic, 0) + pocet > zaznam['sklad']:
        flash('Neplatné množství nebo nedostatek kusů.')
    else:
        kosik[klic] = kosik.get(klic, 0) + pocet
        session['kosik'] = kosik
        flash('Kopačky jsou v košíku.')
    return redirect(url_for('kosik'))


@app.route('/kosik')
def kosik():
    polozky = db_app.polozky_kosiku(kosik_data())
    return render_template('kosik.html', polozky=polozky, celkem=sum(x['soucet'] for x in polozky))


@app.route('/kosik/upravit', methods=['POST'])
def upravit_kosik():
    klic = request.form.get('klic', '')
    pocet = cele_cislo(request.form.get('mnozstvi'), -1)
    kosik = kosik_data()
    if klic in kosik and pocet >= 0:
        if pocet == 0:
            kosik.pop(klic)
        else:
            kosik[klic] = pocet
        session['kosik'] = kosik
    else:
        flash('Zadej platné množství.')
    return redirect(url_for('kosik'))


@app.route('/objednat', methods=['GET', 'POST'])
@vyzaduje_login
def objednat():
    polozky = db_app.polozky_kosiku(kosik_data())
    if not polozky:
        flash('Košík je prázdný.')
        return redirect(url_for('kosik'))
    if request.method == 'POST':
        try:
            oid = db_app.vytvor_objednavku(
                session['uid'], kosik_data(), request.form.get('platba'), request.form.get('doprava')
            )
            session['kosik'] = {}
            flash(f'Objednávka číslo {oid} byla vytvořena. Platba je jen ukázková.')
            return redirect(url_for('moje_objednavky'))
        except (ValueError, sqlite3.Error) as chyba:
            flash(str(chyba) if isinstance(chyba, ValueError) else 'Databáze teď objednávku nemůže uložit.')
    return render_template('objednat.html', polozky=polozky, celkem=sum(x['soucet'] for x in polozky))


@app.route('/moje-objednavky')
@vyzaduje_login
def moje_objednavky():
    objednavky, polozky = db_app.objednavky_uzivatele(session['uid'])
    return render_template('objednavky.html', objednavky=objednavky, polozky=polozky)


@app.route('/zrusit-objednavku/<int:oid>', methods=['POST'])
@vyzaduje_login
def zrusit_objednavku(oid):
    try:
        vysledek = db_app.zrusit_objednavku(session['uid'], oid)
        if vysledek == 'neexistuje':
            flash('Tato objednávka neexistuje.')
        elif vysledek == 'nelze':
            flash('Tuto objednávku už nejde zrušit.')
        else:
            flash('Objednávka byla úspěšně zrušena.')
    except sqlite3.Error:
        flash('Objednávku se nepodařilo zrušit.')
    return redirect(url_for('moje_objednavky'))


@app.route('/admin')
@vyzaduje_admin
def admin():
    data = db_app.admin_data(cele_cislo(request.args.get('uprav')))
    return render_template('admin.html', **data)


@app.route('/admin/produkt', methods=['POST'])
@vyzaduje_admin
def admin_produkt():
    pid = cele_cislo(request.form.get('id'))
    nazev = request.form.get('nazev', '').strip()
    znacka = request.form.get('znacka', '').strip()
    popis = request.form.get('popis', '').strip()
    cena = cele_cislo(request.form.get('cena'), -1)
    kid = cele_cislo(request.form.get('kategorie_id'))
    vid = cele_cislo(request.form.get('velikost_id'))
    sklad = cele_cislo(request.form.get('sklad'), -1)
    soubor = request.files.get('obrazek')
    nazev_obrazku = ''

    if not nazev or not znacka or not popis or cena < 0 or sklad < 0:
        flash('Vyplň všechna pole. Cena a sklad nesmí být záporné.')
        return redirect(url_for('admin'))

    if soubor and soubor.filename:
        if not povoleny_obrazek(soubor.filename):
            flash('Nepodporovaný formát obrázku. Použij JPG, JPEG, PNG, WEBP nebo GIF.')
            return redirect(url_for('admin'))
        soubor.seek(0, os.SEEK_END)
        velikost_souboru = soubor.tell()
        soubor.seek(0)
        if velikost_souboru > MAX_OBRAZEK_MB * 1024 * 1024:
            flash(f'Obrázek je příliš velký. Maximum je {MAX_OBRAZEK_MB} MB.')
            return redirect(url_for('admin'))

        pripona = secure_filename(soubor.filename).rsplit('.', 1)[1].lower()
        nazev_obrazku = f'produkt-{uuid.uuid4().hex}.{pripona}'
        OBRAZKY.mkdir(parents=True, exist_ok=True)
        soubor.save(OBRAZKY / nazev_obrazku)

    try:
        db_app.uloz_produkt(pid, nazev, znacka, popis, cena, kid, vid, sklad, nazev_obrazku)
        flash('Produkt včetně obrázku byl uložen.' if nazev_obrazku else 'Produkt uložen.')
    except ValueError as chyba:
        if nazev_obrazku:
            (OBRAZKY / nazev_obrazku).unlink(missing_ok=True)
        flash('Produkt se nepodařilo uložit: ' + str(chyba))
    except sqlite3.IntegrityError:
        if nazev_obrazku:
            (OBRAZKY / nazev_obrazku).unlink(missing_ok=True)
        flash('Produkt se nepodařilo uložit, zkontroluj kategorii a velikost.')
    return redirect(url_for('admin'))

@app.route('/admin/skryt/<int:pid>', methods=['POST'])
@vyzaduje_admin
def admin_skryt(pid):
    zmena = db_app.prepnout_produkt(pid)
    if zmena.rowcount:
        flash('Viditelnost produktu byla změněna.')
    else:
        flash('Produkt neexistuje.')
    return redirect(url_for('admin'))


@app.route('/admin/stav/<int:oid>', methods=['POST'])
@vyzaduje_admin
def admin_stav(oid):
    novy = request.form.get('stav')
    if novy not in ('nova', 'zaplacena', 'odeslana', 'zrusena'):
        flash('Neplatný stav.')
        return redirect(url_for('admin'))
    vysledek = db_app.zmenit_stav_objednavky(oid, novy)
    if vysledek == 'neexistuje':
        flash('Objednávka neexistuje.')
    elif vysledek == 'zrusena':
        flash('Zrušenou objednávku už nejde obnovit.')
    else:
        flash('Stav objednávky změněn.')
    return redirect(url_for('admin'))


@app.route('/o-projektu')
def o_projektu():
    return render_template('o_projektu.html')


@app.errorhandler(403)
@app.errorhandler(404)
@app.errorhandler(405)
@app.errorhandler(500)
def chyba(err):
    zpravy = {
        403: 'Sem smí jen administrátor.',
        404: 'Stránku nebo produkt jsme nenašli.',
        405: 'Tuhle akci tady nejde provést.',
        500: 'Něco se pokazilo. Zkus to prosím znovu.'
    }
    return render_template('chyba.html', zprava=zpravy.get(err.code, 'Chyba')), err.code


if __name__ == '__main__':
    db_app.priprav_db()
    app.run(debug=False)
