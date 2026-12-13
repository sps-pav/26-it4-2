import sqlite3
from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from db import get_connection

ucty_bp = Blueprint("ucty", __name__)


@ucty_bp.route("/registrace", methods=["GET", "POST"])
def registrace():
    if request.method == "POST":
        jmeno = (request.form.get("jmeno") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        heslo = request.form.get("heslo") or ""

        if not jmeno or not email or len(heslo) < 6:
            flash("Vyplňte všechna pole; heslo musí mít alespoň 6 znaků.", "error")
            return render_template("registrace.html")

        heslo_hash = generate_password_hash(heslo)

        try:
            with get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO uzivatel (jmeno, email, heslo_hash, id_role)
                    VALUES (?, ?, ?, 1)
                    """,
                    (jmeno, email, heslo_hash),
                )
        except sqlite3.IntegrityError:
            flash("Účet s tímto e-mailem už existuje.", "error")
            return render_template("registrace.html")

        flash("Registrace proběhla úspěšně. Nyní se můžete přihlásit.", "ok")
        return redirect(url_for("ucty.prihlaseni"))

    return render_template("registrace.html")


@ucty_bp.route("/prihlaseni", methods=["GET", "POST"])
def prihlaseni():
    if request.method == "POST":
        email = (request.form.get("email") or "").strip().lower()
        heslo = request.form.get("heslo") or ""

        with get_connection() as conn:
            uzivatel = conn.execute(
                """
                SELECT u.id_uzivatel, u.jmeno, u.email, u.heslo_hash, r.nazev AS role
                FROM uzivatel u
                JOIN role r ON r.id_role = u.id_role
                WHERE u.email = ?
                """,
                (email,),
            ).fetchone()

        if uzivatel and check_password_hash(uzivatel["heslo_hash"], heslo):
            session["uzivatel_id"] = uzivatel["id_uzivatel"]
            session["uzivatel_jmeno"] = uzivatel["jmeno"]
            session["uzivatel_email"] = uzivatel["email"]
            session["uzivatel_role"] = uzivatel["role"]
            flash(f"Přihlášení jako {uzivatel['jmeno']}.", "ok")
            return redirect(url_for("katalog.seznam_produktu"))

        flash("Neplatný e-mail nebo heslo.", "error")

    return render_template("prihlaseni.html")


@ucty_bp.route("/odhlaseni")
def odhlaseni():
    session.clear()
    flash("Byli jste odhlášeni.", "ok")
    return redirect(url_for("katalog.index"))
