@echo off
REM ==========================================================
REM  Spusteni e-shopu Hebka na Windows.
REM  Staci na tenhle soubor dvakrat kliknout.
REM  Pri prvnim spusteni se nainstaluje Flask (chvili to trva).
REM ==========================================================

REM Prejdeme do slozky, ve ktere je tento soubor
cd /d "%~dp0"

REM Kdyz jeste neexistuje virtualni prostredi .venv, vytvorime ho
if not exist .venv (
    echo Vytvarim virtualni prostredi .venv ...
    python -m venv .venv
)

REM Zapneme virtualni prostredi a nainstalujeme knihovny
call .venv\Scripts\activate
pip install -r requirements.txt

echo.
echo ==========================================================
echo  E-shop bezi. Otevri v prohlizeci:  http://127.0.0.1:8000
echo  Vypnuti: zavri tohle okno (nebo Ctrl+C)
echo ==========================================================
python app.py
pause
