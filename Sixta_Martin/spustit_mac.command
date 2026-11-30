#!/bin/bash
# ==========================================================
#  Spuštění e-shopu Hebká na Macu.
#  Stačí na tenhle soubor dvakrát kliknout.
#  Při prvním spuštění se nainstaluje Flask (chvíli to trvá).
# ==========================================================

# Přejdeme do složky, ve které je tento soubor
cd "$(dirname "$0")"

# Když ještě neexistuje virtuální prostředí .venv, vytvoříme ho
if [ ! -d .venv ]; then
    echo "Vytvářím virtuální prostředí .venv ..."
    python3 -m venv .venv
fi

# Zapneme virtuální prostředí a nainstalujeme knihovny
source .venv/bin/activate
pip install -r requirements.txt

echo
echo "=========================================================="
echo " E-shop běží. Otevři v prohlížeči:  http://127.0.0.1:8000"
echo " Vypnutí: Ctrl+C nebo zavři okno terminálu"
echo "=========================================================="
python app.py
