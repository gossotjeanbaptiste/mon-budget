"""Lance Trésora : python -m tresora (ce que fait « Lancer Trésora.bat »)."""
import os
import webbrowser

from .app import PORT, app

if os.environ.get("BUDGET_SANS_NAVIGATEUR") != "1":
    webbrowser.open(f"http://127.0.0.1:{PORT}")
app.run(host="127.0.0.1", port=PORT)  # 127.0.0.1 : visible seulement depuis ton PC
