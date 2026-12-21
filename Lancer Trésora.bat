@echo off
rem Lance Tresora sur http://127.0.0.1:8765 (ferme cette fenetre pour arreter)
cd /d "%~dp0"
python --version >nul 2>&1
if errorlevel 1 (
  echo Python n'est pas installe sur ce PC, ou pas dans le PATH.
  echo Installe-le depuis https://www.python.org/downloads/ en cochant "Add python.exe to PATH", puis relance.
  pause
  exit /b 1
)
python -m pip install -q --disable-pip-version-check -r requirements.txt
if errorlevel 1 (
  echo Impossible d'installer les librairies : il faut internet la premiere fois.
  pause
  exit /b 1
)
python -m tresora
if errorlevel 1 pause
