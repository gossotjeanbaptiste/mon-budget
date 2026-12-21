from flask import redirect
from flask import request
from flask import url_for

import tresora.app as appli


@appli.app.before_request
def exiger_connexion():
    # Après le jeton CSRF : toute page demande le mot de passe, une fois par lancement (la clé de session change à chaque fois).
    if request.routing_exception is not None:
        return None  # hôte inconnu, page absente : Flask répond 400 ou 404, rien n'est servi
    if not appli.connecte() and request.endpoint not in ("connexion", "static"):
        return redirect(url_for("connexion"))
