from flask import abort
from flask import request
from flask import session
import secrets

import tresora.app as appli


@appli.app.before_request
def jeton_csrf():
    # Une autre page web ouverte dans le navigateur ne doit pas pouvoir modifier ton fichier.
    session.setdefault("csrf", secrets.token_hex(16))
    if request.method == "POST" and not secrets.compare_digest(request.form.get("csrf", ""), session["csrf"]):
        abort(400, "Formulaire expiré : recharge la page.")
