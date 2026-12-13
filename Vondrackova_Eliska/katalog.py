from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from db import get_connection

katalog_bp = Blueprint("katalog", __name__)

SORT_MAP = {
    "cena_asc": "p.cena ASC",
    "cena_desc": "p.cena DESC",
    "nazev_asc": "p.nazev COLLATE NOCASE ASC",
}


@katalog_bp.route("/")
def index():
    with get_connection() as conn:
        doporucene = conn.execute(
            """
            SELECT id_produkt, nazev, popis, cena, sklad, obrazek
            FROM produkt
            WHERE viditelny = 1 AND doporuceny = 1
            ORDER BY id_produkt ASC
            LIMIT 3
            """
        ).fetchall()
    return render_template("index.html", doporucene=doporucene)


@katalog_bp.route("/katalog")
def seznam_produktu():
    kategorie_id = request.args.get("kategorie", type=int)
    hledani = (request.args.get("q") or "").strip()
    razeni = request.args.get("razeni", "nazev_asc")
    order_clause = SORT_MAP.get(razeni, "p.nazev COLLATE NOCASE ASC")

    sql = """
        SELECT DISTINCT p.id_produkt, p.nazev, p.popis, p.cena, p.sklad, p.obrazek
        FROM produkt p
        LEFT JOIN produkt_kategorie pk ON pk.id_produkt = p.id_produkt
        WHERE p.viditelny = 1
    """
    params: list[object] = []

    if kategorie_id:
        sql += " AND pk.id_kategorie = ?"
        params.append(kategorie_id)

    if hledani:
        sql += " AND (p.nazev LIKE ? OR p.popis LIKE ?)"
        vzorek = f"%{hledani}%"
        params.extend([vzorek, vzorek])

    sql += f" ORDER BY {order_clause}"

    with get_connection() as conn:
        kategorie = conn.execute(
            "SELECT id_kategorie, nazev FROM kategorie ORDER BY nazev ASC"
        ).fetchall()
        produkty = conn.execute(sql, params).fetchall()

    return render_template(
        "katalog.html",
        produkty=produkty,
        kategorie=kategorie,
        vybrana_kategorie=kategorie_id,
        hledani=hledani,
        razeni=razeni,
    )


@katalog_bp.route("/produkt/<int:id_produkt>")
def detail_produktu(id_produkt: int):
    with get_connection() as conn:
        produkt = conn.execute(
            "SELECT * FROM produkt WHERE id_produkt = ? AND viditelny = 1",
            (id_produkt,),
        ).fetchone()
        kategorie = conn.execute(
            """
            SELECT k.nazev
            FROM kategorie k
            JOIN produkt_kategorie pk ON pk.id_kategorie = k.id_kategorie
            WHERE pk.id_produkt = ?
            """,
            (id_produkt,),
        ).fetchall()

    if produkt is None:
        return render_template("produkt.html", produkt=None, kategorie=[]), 404

    return render_template("produkt.html", produkt=produkt, kategorie=kategorie)


@katalog_bp.route("/o-nas")
def o_nas():
    return render_template("o-nas.html")


@katalog_bp.route("/kontakt", methods=["GET", "POST"])
def kontakt():
    if request.method == "POST":
        jmeno = (request.form.get("jmeno") or "").strip()
        email = (request.form.get("email") or "").strip()
        zprava = (request.form.get("zprava") or "").strip()

        if not jmeno or not email or not zprava:
            flash("Vyplňte prosím jméno, e-mail i text zprávy.", "error")
            return render_template("kontakt.html")

        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO kontaktni_zprava (id_uzivatel, jmeno, email, zprava)
                VALUES (?, ?, ?, ?)
                """,
                (session.get("uzivatel_id"), jmeno, email, zprava),
            )
        flash("Zpráva byla úspěšně odeslána. Děkujeme!", "ok")
        return redirect(url_for("katalog.kontakt"))

    return render_template("kontakt.html")
