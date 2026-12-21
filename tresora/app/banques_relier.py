from flask import flash
from flask import redirect
from flask import request
from flask import session
from flask import url_for
import secrets

from tresora import banques
import tresora.app as appli


@appli.app.post("/banques/relier")
def banques_relier():
    etat = banques.charger(appli.BANQUES)
    nom = request.form.get("banque", "")
    if nom not in etat["liste"]:
        flash("Choisis une banque dans la liste.", "erreur")
        return redirect(url_for("page_banques"))
    session["banque_etat"] = secrets.token_urlsafe(16)  # vérifié au retour : la réponse vient bien de cette demande
    try:
        url = banques.demarrer(etat["app_id"], appli.CLE["pem"], nom, "FR", session["banque_etat"],
                               appli.retour_banque(), etat["liste"][nom])
    except banques.ErreurBanque as e:
        flash(str(e), "erreur")
        return redirect(url_for("page_banques"))
    return redirect(url)
