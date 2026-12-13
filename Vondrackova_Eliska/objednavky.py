import sqlite3
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from db import get_connection

objednavky_bp = Blueprint("objednavky", __name__)


@objednavky_bp.route("/objednat", methods=["GET", "POST"])
def vytvorit_objednavku():
    cart = session.get("kosik", {})
    if not cart:
        flash("Košík je prázdný.", "error")
        return redirect(url_for("katalog.seznam_produktu"))

    uzivatel_id = session.get("uzivatel_id")

    with get_connection() as conn:
        zpusoby_platby = conn.execute(
            "SELECT id_platba, nazev FROM zpusob_platby ORDER BY id_platba"
        ).fetchall()

        if request.method == "POST":
            jmeno_prijemce = (request.form.get("jmeno_prijemce") or "").strip()
            email_prijemce = (request.form.get("email_prijemce") or "").strip().lower()
            adresa = (request.form.get("adresa") or "").strip()
            mesto = (request.form.get("mesto") or "").strip()
            psc = (request.form.get("psc") or "").strip()
            id_platba = request.form.get("id_platba", type=int)

            if not all([jmeno_prijemce, email_prijemce, adresa, mesto, psc, id_platba]):
                flash("Vyplňte všechny údaje pro doručení, e-mail i způsob platby.", "error")
                return render_template("objednat.html", zpusoby_platby=zpusoby_platby)

            try:
                conn.execute("BEGIN IMMEDIATE;")

                cur = conn.execute(
                    """
                    INSERT INTO objednavka
                        (id_uzivatel, id_stav, id_platba, jmeno_prijemce, email_prijemce, adresa, mesto, psc)
                    VALUES (?, 1, ?, ?, ?, ?, ?, ?)
                    """,
                    (uzivatel_id, id_platba, jmeno_prijemce, email_prijemce, adresa, mesto, psc),
                )
                id_objednavka = cur.lastrowid

                for raw_id, raw_qty in cart.items():
                    id_prod = int(raw_id)
                    qty = int(raw_qty)
                    prod = conn.execute(
                        "SELECT nazev, cena, sklad FROM produkt WHERE id_produkt = ? AND viditelny = 1",
                        (id_prod,),
                    ).fetchone()

                    if prod is None or prod["sklad"] < qty:
                        raise ValueError(f"Nedostatek kusů skladem pro produkt ID {id_prod}.")

                    conn.execute(
                        """
                        INSERT INTO polozka_objednavky (id_objednavka, id_produkt, mnozstvi, cena_za_kus)
                        VALUES (?, ?, ?, ?)
                        """,
                        (id_objednavka, id_prod, qty, prod["cena"]),
                    )
                    conn.execute(
                        "UPDATE produkt SET sklad = sklad - ? WHERE id_produkt = ?",
                        (qty, id_prod),
                    )

                conn.commit()
                session["kosik"] = {}
                session.modified = True
                flash(f"Objednávka č. {id_objednavka} byla úspěšně vytvořena.", "ok")
                return redirect(url_for("katalog.seznam_produktu"))

            except (sqlite3.Error, ValueError) as exc:
                conn.rollback()
                flash(f"Objednávku se nepodařilo dokončit: {exc}", "error")

    return render_template("objednat.html", zpusoby_platby=zpusoby_platby)
