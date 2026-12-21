@echo off
rem Lance Mon budget sur http://127.0.0.1:8765 (ferme cette fenetre pour arreter)
cd /d "%~dp0"
python app.py
if errorlevel 1 pause
