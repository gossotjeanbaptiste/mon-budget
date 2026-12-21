from flask import render_template
from flask import session
import os
import threading

import tresora.app as appli


@appli.app.post("/quitter")
def quitter():
    session.clear()
    # Arrête l'appli juste après avoir envoyé la page (la fenêtre du lanceur se ferme seule)  :
    # chaque écriture Excel est terminée avant la réponse de sa requête, rien n'est perdu.
    threading.Timer(0.5, os._exit, (0,)).start()
    return render_template("connexion.html", ferme=True)
