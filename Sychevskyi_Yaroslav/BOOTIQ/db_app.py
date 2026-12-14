"""Databázová vrstva aplikace – všechna práce se SQLite je zde."""
import sqlite3
from werkzeug.security import generate_password_hash
from db_config import DB_PATH


def db():
    spojeni = sqlite3.connect(DB_PATH)
    spojeni.row_factory = sqlite3.Row
    spojeni.execute('PRAGMA foreign_keys = ON')
    return spojeni


def priprav_db():
    with db() as spojeni:
        spojeni.executescript((DB_PATH.parent / 'databaze/schema.sql').read_text(encoding='utf-8'))
        spojeni.executescript((DB_PATH.parent / 'databaze/data.sql').read_text(encoding='utf-8'))
        if not spojeni.execute('SELECT 1 FROM uzivatele LIMIT 1').fetchone():
            pro_role = [
                ('Zakaznik', 'zakaznik@demo.cz', 'zakaznik'),
                ('Administrator', 'admin@demo.cz', 'admin'),
                ('Skladnik', 'sklad@demo.cz', 'spravce_skladu')
            ]
            for jmeno, email, role in pro_role:
                role_id = spojeni.execute('SELECT id FROM role WHERE nazev=?', (role,)).fetchone()['id']
                spojeni.execute(
                    'INSERT INTO uzivatele(jmeno,email,heslo,role_id) VALUES(?,?,?,?)',
                    (jmeno, email, generate_password_hash('demo1234'), role_id)
                )
            zakaznik_id = spojeni.execute(
                'SELECT id FROM uzivatele WHERE email=?', ('zakaznik@demo.cz',)
            ).fetchone()['id']
            for produkt_id, velikost_id in [(1, 1), (2, 2), (3, 3)]:
                cena = spojeni.execute('SELECT cena FROM produkty WHERE id=?', (produkt_id,)).fetchone()['cena']
                spojeni.execute(
                    "INSERT INTO objednavky(uzivatel_id,stav,platba,doprava) VALUES(?,'odeslana','dobirka','kuryr')",
                    (zakaznik_id,)
                )
                oid = spojeni.execute('SELECT last_insert_rowid()').fetchone()[0]
                spojeni.execute(
                    '''INSERT INTO polozky_objednavky
                       (objednavka_id,produkt_id,velikost_id,mnozstvi,cena_za_kus)
                       VALUES(?,?,?,?,?)''', (oid, produkt_id, velikost_id, 1, cena)
                )


def uvodni_produkty():
    with db() as s:
        return s.execute('SELECT * FROM produkty WHERE aktivni=1 ORDER BY id DESC LIMIT 6').fetchall()


def katalog(hledat, kategorie, znacka, velikost, cena_od, cena_do, razeni, skladem=False):
    poradi = {
        'nazev': 'p.nazev ASC',
        'nejlevnejsi': 'p.cena ASC',
        'nejdrazsi': 'p.cena DESC',
        'nejnovejsi': 'p.id DESC'
    }
    sql = '''SELECT p.*, k.nazev AS kategorie
             FROM produkty p JOIN kategorie k ON p.kategorie_id=k.id
             WHERE p.aktivni=1 AND (p.nazev LIKE ? OR p.znacka LIKE ? OR p.popis LIKE ? OR k.nazev LIKE ?)'''
    text = '%' + hledat + '%'
    parametry = [text, text, text, text]
    if kategorie > 0:
        sql += ' AND k.id=?'
        parametry.append(kategorie)
    if znacka:
        sql += ' AND p.znacka=?'
        parametry.append(znacka)
    if velikost > 0:
        sql += ''' AND p.id IN (SELECT pv.produkt_id FROM produkt_velikost pv
                                 JOIN velikosti v ON v.id=pv.velikost_id
                                 WHERE v.cislo=? AND pv.sklad>0)'''
        parametry.append(velikost)
    if cena_od > 0:
        sql += ' AND p.cena>=?'
        parametry.append(cena_od)
    if cena_do > 0:
        sql += ' AND p.cena<=?'
        parametry.append(cena_do)
    if skladem:
        sql += ''' AND EXISTS (
            SELECT 1 FROM produkt_velikost pv
            WHERE pv.produkt_id=p.id AND pv.sklad>0
        )'''
    sql += ' ORDER BY ' + poradi.get(razeni, poradi['nazev'])
    with db() as s:
        seznam = s.execute(sql, parametry).fetchall()
        kategorie_list = s.execute('SELECT * FROM kategorie').fetchall()
        znacky_list = s.execute('SELECT DISTINCT znacka FROM produkty WHERE aktivni=1 ORDER BY znacka').fetchall()
        velikosti_list = s.execute('SELECT cislo FROM velikosti ORDER BY cislo').fetchall()
    return seznam, kategorie_list, znacky_list, velikosti_list


def detail_produktu(pid):
    with db() as s:
        produkt = s.execute('SELECT * FROM produkty WHERE id=? AND aktivni=1', (pid,)).fetchone()
        velikosti = s.execute('''SELECT v.id, v.cislo, pv.sklad FROM produkt_velikost pv
            JOIN velikosti v ON v.id=pv.velikost_id WHERE pv.produkt_id=? ORDER BY v.cislo''', (pid,)).fetchall()
    return produkt, velikosti


def vytvor_uzivatele(jmeno, email, heslo):
    with db() as s:
        s.execute('INSERT INTO uzivatele(jmeno,email,heslo,role_id) VALUES(?,?,?,1)',
                  (jmeno, email, generate_password_hash(heslo)))


def najdi_uzivatele(email):
    with db() as s:
        return s.execute('''SELECT u.*, r.nazev AS role FROM uzivatele u
            JOIN role r ON r.id=u.role_id WHERE u.email=?''', (email,)).fetchone()


def dostupny_sklad(pid, vid):
    with db() as s:
        return s.execute('''SELECT pv.sklad FROM produkt_velikost pv JOIN produkty p ON p.id=pv.produkt_id
            WHERE pv.produkt_id=? AND pv.velikost_id=? AND p.aktivni=1''', (pid, vid)).fetchone()


def polozky_kosiku(kosik):
    vysledek = []
    with db() as s:
        for klic, pocet in kosik.items():
            pid, vid = map(int, klic.split(':'))
            produkt = s.execute('''SELECT p.id, p.nazev, p.cena, v.cislo AS velikost, pv.sklad
                FROM produkty p JOIN produkt_velikost pv ON pv.produkt_id=p.id
                JOIN velikosti v ON v.id=pv.velikost_id
                WHERE p.id=? AND v.id=? AND p.aktivni=1''', (pid, vid)).fetchone()
            if produkt and pocet > 0:
                vysledek.append({'klic': klic, 'nazev': produkt['nazev'], 'cena': produkt['cena'],
                    'velikost': produkt['velikost'], 'mnozstvi': pocet, 'sklad': produkt['sklad'],
                    'soucet': produkt['cena'] * pocet})
    return vysledek


def vytvor_objednavku(uid, kosik, platba, doprava):
    if not kosik or platba not in ('dobirka', 'prevod') or doprava not in ('kuryr', 'vydejni_misto'):
        raise ValueError('Zkontroluj košík, platbu a dopravu.')
    spojeni = db()
    try:
        spojeni.execute('BEGIN IMMEDIATE')
        spojeni.execute('INSERT INTO objednavky(uzivatel_id,platba,doprava) VALUES(?,?,?)', (uid, platba, doprava))
        oid = spojeni.execute('SELECT last_insert_rowid()').fetchone()[0]
        for klic, pocet in kosik.items():
            try:
                pid, vid = map(int, klic.split(':'))
            except (ValueError, AttributeError):
                raise ValueError('Košík obsahuje neplatnou položku.')
            if not isinstance(pocet, int) or pocet < 1:
                raise ValueError('Množství musí být větší než nula.')
            produkt = spojeni.execute('''SELECT p.cena, pv.sklad FROM produkty p JOIN produkt_velikost pv
                ON pv.produkt_id=p.id WHERE p.id=? AND pv.velikost_id=? AND p.aktivni=1''', (pid, vid)).fetchone()
            if not produkt or produkt['sklad'] < pocet:
                raise ValueError('Některé kopačky už nejsou v požadovaném množství skladem.')
            spojeni.execute('UPDATE produkt_velikost SET sklad=sklad-? WHERE produkt_id=? AND velikost_id=?', (pocet, pid, vid))
            spojeni.execute('''INSERT INTO polozky_objednavky
                (objednavka_id,produkt_id,velikost_id,mnozstvi,cena_za_kus) VALUES(?,?,?,?,?)''',
                (oid, pid, vid, pocet, produkt['cena']))
        spojeni.commit()
        return oid
    except (ValueError, sqlite3.Error):
        spojeni.rollback()
        raise
    finally:
        spojeni.close()


def objednavky_uzivatele(uid):
    with db() as s:
        objednavky = s.execute('SELECT * FROM prehled_objednavek WHERE uzivatel_id=? ORDER BY id DESC', (uid,)).fetchall()
        polozky = s.execute('''SELECT po.objednavka_id, p.nazev, v.cislo AS velikost, po.mnozstvi, po.cena_za_kus
            FROM polozky_objednavky po JOIN produkty p ON p.id=po.produkt_id
            JOIN velikosti v ON v.id=po.velikost_id JOIN objednavky o ON o.id=po.objednavka_id
            WHERE o.uzivatel_id=?''', (uid,)).fetchall()
    return objednavky, polozky


def zrusit_objednavku(uid, oid):
    s = db()
    try:
        s.execute('BEGIN IMMEDIATE')
        objednavka = s.execute('SELECT stav FROM objednavky WHERE id=? AND uzivatel_id=?', (oid, uid)).fetchone()
        if objednavka is None:
            return 'neexistuje'
        if objednavka['stav'] != 'nova':
            return 'nelze'
        polozky = s.execute('SELECT * FROM polozky_objednavky WHERE objednavka_id=?', (oid,)).fetchall()
        for p in polozky:
            s.execute('''UPDATE produkt_velikost SET sklad=sklad+? WHERE produkt_id=? AND velikost_id=?''',
                      (p['mnozstvi'], p['produkt_id'], p['velikost_id']))
        s.execute("UPDATE objednavky SET stav='zrusena' WHERE id=?", (oid,))
        s.commit()
        return 'ok'
    except sqlite3.Error:
        s.rollback()
        raise
    finally:
        s.close()


def admin_data(uprav_id=0):
    with db() as s:
        uprava = s.execute('SELECT * FROM produkty WHERE id=?', (uprav_id,)).fetchone() if uprav_id else None
        velikosti_upravy = s.execute('''SELECT v.id, v.cislo, pv.sklad FROM produkt_velikost pv
            JOIN velikosti v ON v.id=pv.velikost_id WHERE pv.produkt_id=? ORDER BY v.cislo''',
            (uprav_id,)).fetchall() if uprava else []
        produkty = s.execute('SELECT * FROM produkty ORDER BY id').fetchall()
        objednavky = s.execute('''SELECT v.*, u.email FROM prehled_objednavek v
            JOIN uzivatele u ON u.id=v.uzivatel_id ORDER BY v.id DESC''').fetchall()
        trzby = s.execute("SELECT COALESCE(SUM(celkem),0) FROM prehled_objednavek WHERE stav!='zrusena'").fetchone()[0]
        prodeje = s.execute('SELECT COALESCE(SUM(mnozstvi),0) FROM polozky_objednavky').fetchone()[0]
        sklady = s.execute('SELECT * FROM velikosti ORDER BY cislo').fetchall()
        kategorie = s.execute('SELECT * FROM kategorie').fetchall()
        statistika = s.execute('''SELECT p.nazev, COALESCE(SUM(po.mnozstvi),0) AS kusy
            FROM produkty p LEFT JOIN polozky_objednavky po ON po.produkt_id=p.id
            GROUP BY p.id ORDER BY kusy DESC LIMIT 3''').fetchall()
        trzby_kategorie = s.execute('''SELECT k.nazev, SUM(po.mnozstvi * po.cena_za_kus) AS trzba, SUM(po.mnozstvi) AS kusy
            FROM kategorie k JOIN produkty p ON p.kategorie_id=k.id
            JOIN polozky_objednavky po ON po.produkt_id=p.id JOIN objednavky o ON o.id=po.objednavka_id
            WHERE o.stav!='zrusena' GROUP BY k.id
            HAVING SUM(po.mnozstvi * po.cena_za_kus)>0 ORDER BY trzba DESC''').fetchall()
        prumer = s.execute('''SELECT COUNT(*) AS pocet, COALESCE(AVG(celkem),0) AS prumer
            FROM prehled_objednavek WHERE stav!='zrusena' ''').fetchone()
        nad_prumerem = s.execute('''SELECT nazev, cena FROM produkty
            WHERE aktivni=1 AND cena>(SELECT AVG(cena) FROM produkty WHERE aktivni=1)
            ORDER BY cena DESC LIMIT 5''').fetchall()
    return locals_data(uprava, produkty, objednavky, trzby, prodeje, sklady, kategorie,
                       statistika, trzby_kategorie, prumer, nad_prumerem, velikosti_upravy)


def locals_data(uprava, produkty, objednavky, trzby, prodeje, sklady, kategorie,
                statistika, trzby_kategorie, prumer, nad_prumerem, velikosti_upravy):
    return dict(uprava=uprava, produkty=produkty, objednavky=objednavky, trzby=trzby,
                prodeje=prodeje, sklady=sklady, kategorie=kategorie, statistika=statistika,
                trzby_kategorie=trzby_kategorie, prumer=prumer, nad_prumerem=nad_prumerem,
                velikosti_upravy=velikosti_upravy)


def uloz_produkt(pid, nazev, znacka, popis, cena, kid, vid, sklad, obrazek=''):
    with db() as s:
        if pid:
            if obrazek:
                zmena = s.execute('''UPDATE produkty
                    SET nazev=?,znacka=?,popis=?,cena=?,kategorie_id=?,obrazek=? WHERE id=?''',
                    (nazev, znacka, popis, cena, kid, obrazek, pid))
            else:
                zmena = s.execute('''UPDATE produkty
                    SET nazev=?,znacka=?,popis=?,cena=?,kategorie_id=? WHERE id=?''',
                    (nazev, znacka, popis, cena, kid, pid))
            if not zmena.rowcount:
                raise ValueError('Produkt neexistuje.')
        else:
            s.execute('''INSERT INTO produkty(nazev,znacka,popis,cena,kategorie_id,obrazek)
                VALUES(?,?,?,?,?,?)''', (nazev, znacka, popis, cena, kid, obrazek))
            pid = s.execute('SELECT last_insert_rowid()').fetchone()[0]
        s.execute('''INSERT INTO produkt_velikost(produkt_id,velikost_id,sklad) VALUES(?,?,?)
            ON CONFLICT(produkt_id,velikost_id) DO UPDATE SET sklad=excluded.sklad''', (pid, vid, sklad))


def prepnout_produkt(pid):
    with db() as s:
        return s.execute('UPDATE produkty SET aktivni=1-aktivni WHERE id=?', (pid,))


def zmenit_stav_objednavky(oid, novy):
    with db() as s:
        stary = s.execute('SELECT stav FROM objednavky WHERE id=?', (oid,)).fetchone()
        if not stary:
            return 'neexistuje'
        if stary['stav'] == 'zrusena' and novy != 'zrusena':
            return 'zrusena'
        if novy == 'zrusena' and stary['stav'] != 'zrusena':
            polozky = s.execute('SELECT * FROM polozky_objednavky WHERE objednavka_id=?', (oid,)).fetchall()
            for p in polozky:
                s.execute('UPDATE produkt_velikost SET sklad=sklad+? WHERE produkt_id=? AND velikost_id=?',
                          (p['mnozstvi'], p['produkt_id'], p['velikost_id']))
        s.execute('UPDATE objednavky SET stav=? WHERE id=?', (novy, oid))
        return 'ok'
