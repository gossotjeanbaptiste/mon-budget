from flask import flash
from flask import redirect
from flask import request
from flask import url_for

from tresora import classeur
from tresora.classeur import ErreurClasseur
from tresora.classeur import lire_virement
import tresora.app as appli


@appli.app.post("/virements")
def ajouter_virement():
    c = appli.ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    try:
        v = lire_virement(request.form, classeur.annee(c))
        classeur.ajouter_virement(c, v)
        classeur.enregistrer(c, appli.SAUVEGARDES)
        flash(f"Virement ajouté : {appli.eur(v['montant'])} de {v['de']} vers {v['vers']}.", "ok")
    except ErreurClasseur as e:
        flash(str(e), "erreur")
    return redirect(url_for("operations") + "#virement")
