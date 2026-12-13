from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from db import get_connection

kosik_bp = Blueprint("kosik", __name__)


def _get_cart() -> dict[str, int]:
    return session.setdefault("kosik", {})


@kosik_bp.route("/kosik")
def prehled_kosiku():
    cart = _get_cart()
    polozky = []
    celkova_cena = 0.0

    if cart:
        ids = [int(k) for k in cart.keys() if int(cart[k]) > 0]
        if ids:
            placeholders = ",".join("?" for _ in ids)
            with get_connection() as conn:
                rows = conn.execute(
                    f"SELECT id_produkt, nazev, cena, sklad FROM produkt WHERE id_produkt IN ({placeholders})",
                    ids,
                ).fetchall()

            for r in rows:
                qty = min(cart[str(r["id_produkt"])], r["sklad"])
                if qty > 0:
                    mezisoucet = float(r["cena"]) * qty
                    celkova_cena += mezisoucet
                    polozky.append(
                        {
                            "id_produkt": r["id_produkt"],
                            "nazev": r["nazev"],
                            "cena": float(r["cena"]),
                            "sklad": r["sklad"],
                            "mnozstvi": qty,
                            "mezisoucet": mezisoucet,
                        }
                    )

    return render_template("kosik.html", polozky=polozky, celkova_cena=celkova_cena)


@kosik_bp.route("/kosik/pridat/<int:id_produkt>", methods=["POST"])
def pridat_do_kosiku(id_produkt: int):
    mnozstvi = max(1, request.form.get("mnozstvi", 1, type=int))
    with get_connection() as conn:
        produkt = conn.execute(
            "SELECT id_produkt, nazev, sklad FROM produkt WHERE id_produkt = ? AND viditelny = 1",
            (id_produkt,),
        ).fetchone()

    if not produkt or produkt["sklad"] < 1:
        flash("Produkt není skladem.", "error")
        return redirect(url_for("katalog.seznam_produktu"))

    cart = _get_cart()
    key = str(id_produkt)
    nove_mnozstvi = min(cart.get(key, 0) + mnozstvi, produkt["sklad"])
    cart[key] = nove_mnozstvi
    session.modified = True
    flash(f"Přidáno do košíku: {produkt['nazev']} ({nove_mnozstvi}×).", "ok")
    return redirect(url_for("kosik.prehled_kosiku"))


@kosik_bp.route("/kosik/odebrat/<int:id_produkt>", methods=["POST"])
def odebrat_z_kosiku(id_produkt: int):
    cart = _get_cart()
    cart.pop(str(id_produkt), None)
    session.modified = True
    flash("Položka byla odstraněna z košíku.", "ok")
    return redirect(url_for("kosik.prehled_kosiku"))
