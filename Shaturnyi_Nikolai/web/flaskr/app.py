import sqlite3
from pathlib import Path
from flask import Flask, redirect, render_template, request, session, Response
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
DATABASE_PATH = Path(__file__).resolve().parents[2] / "databaze" / "eshop.db"

app.config["SECRET_KEY"] = "dev"
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"

@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.before_request
def restrict_admin():
    if "admin" in request.path and (
        'role' not in session or session.get('role') != 'admin'
    ):
        return render_template("apology.html", code=401, message="You are not authorized to access this page")

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        with sqlite3.connect(DATABASE_PATH) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.id, c.title AS category, p.title,
                       p.specs, p.price
                FROM products AS p
                JOIN categories AS c ON c.id = p.category_id
            """)
            products = cursor.fetchall()
        return render_template("index.html", products=products)


@app.route("/product/<int:product_id>", methods=["GET"])
def product(product_id):
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT p.id, p.description, c.title AS category, p.title,
                   p.specs, p.price, p.stock
            FROM products AS p
            JOIN categories AS c ON c.id = p.category_id
            WHERE p.id = ?
        """, (product_id,))
        product = cursor.fetchone()
    if not product:
        return render_template("apology.html", code=404, message="Product not found")
    return render_template("product.html", product=product)

@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        product = cursor.fetchone()
    if not product:
        return render_template("apology.html", code=404, message="Product not found")

    quantity = request.form.get("qty", type=int)
    if quantity is None or quantity < 1:
        return Response("Quantity must be at least 1", status=400)
    if quantity > product["stock"]:
        return Response(f"Only {product['stock']} items are available", status=400)

    cart = {
        str(key): int(value)
        for key, value in session.get("cart", {}).items()
    }
    cart_key = str(product_id)
    cart[cart_key] = cart.get(cart_key, 0) + quantity
    if cart[cart_key] > product["stock"]:
        return Response(f"Only {product['stock']} items are available", status=400)
    session["cart"] = cart
    return redirect("/cart")

@app.route("/remove-from-cart/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = {
        str(key): int(value)
        for key, value in session.get("cart", {}).items()
    }
    cart_key = str(product_id)
    if cart_key in cart:
        del cart[cart_key]
        session["cart"] = cart
    return redirect("/cart")

@app.route("/cart", methods=["GET"])
def cart():
    cart = {
        str(key): int(value)
        for key, value in session.get("cart", {}).items()
    }
    if not cart:
        return render_template("cart.html", products=[], total=0)

    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        product_ids = tuple(int(product_id) for product_id in cart)
        cursor.execute(f"""
            SELECT p.id, c.title AS category, p.title,
                   p.specs, p.price, p.stock
            FROM products AS p
            JOIN categories AS c ON c.id = p.category_id
            WHERE p.id IN ({','.join('?' for _ in product_ids)})
        """, product_ids)
        products = cursor.fetchall()

    total = sum(product["price"] * cart[str(product["id"])] for product in products)
    session["cart"] = cart
    return render_template("cart.html", products=products, cart=cart, total=total)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)