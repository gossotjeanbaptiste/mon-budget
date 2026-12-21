from flask import redirect
from flask import render_template
from flask import url_for

from tresora import banques
from tresora import classeur
from tresora.classeur import COMPTES
import tresora.app as appli


@appli.app.get("/banques")
def page_banques():
    c = appli.ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    etat = banques.charger(appli.BANQUES)
    return render_template("banques.html", etat=etat, comptes=COMPTES, categories=classeur.categories(c), annee=classeur.annee(c),
                           cle_ok=banques.cle_enregistree(appli.BANQUES), cle_ouverte=bool(appli.CLE["pem"]), retour=appli.retour_banque())
