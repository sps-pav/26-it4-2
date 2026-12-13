from flask import Flask, session
from db import init_db
from katalog import katalog_bp
from ucty import ucty_bp
from kosik import kosik_bp
from objednavky import objednavky_bp


def create_app() -> Flask:
    init_db()
    app = Flask(__name__, static_folder=".", static_url_path="/static")
    app.secret_key = "zmenit-v-produkci"

    app.register_blueprint(katalog_bp)
    app.register_blueprint(ucty_bp)
    app.register_blueprint(kosik_bp)
    app.register_blueprint(objednavky_bp)

    @app.context_processor
    def inject_cart_count():
        total = sum(int(v) for v in session.get("kosik", {}).values())
        return {"pocet_v_kosiku": total}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
