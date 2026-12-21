from flask import flash
from flask import redirect
from flask import request
from flask import session
from flask import url_for

from tresora import classeur
from tresora.classeur import ErreurClasseur
from tresora.classeur import lire_operation
import tresora.app as appli


@appli.app.post("/operations")
def ajouter():
    c = appli.ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    try:
        op = lire_operation(request.form, classeur.annee(c), not classeur.prevu_calcule(c))
        classeur.ajouter(c, op)
        classeur.enregistrer(c, appli.SAUVEGARDES)
        flash(f"Ajouté : {op['libelle']} ({appli.eur(op['montant'])}).", "ok")
    except ErreurClasseur as e:
        flash(str(e), "erreur")
        session["brouillon"] = request.form.to_dict()  # on ne perd pas ce qui a été tapé
    return redirect(url_for("operations"))
