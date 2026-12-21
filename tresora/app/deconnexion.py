from flask import redirect
from flask import session
from flask import url_for

import tresora.app as appli


@appli.app.post("/deconnexion")
def deconnexion():
    session.clear()
    appli.CLE["pem"] = ""  # verrouiller Trésora verrouille aussi la clé bancaire
    return redirect(url_for("connexion"))
