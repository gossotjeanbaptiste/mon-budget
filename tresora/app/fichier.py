from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from pathlib import Path
from werkzeug.utils import secure_filename

from tresora import classeur
from tresora.classeur import ErreurClasseur
import tresora.app as appli


@appli.app.route("/fichier", methods=["GET", "POST"])
def fichier():
    if request.method == "POST":
        try:
            envoi = request.files.get("envoi")
            if envoi and envoi.filename:
                nom = secure_filename(envoi.filename) or "plan.xlsx"
                if not nom.lower().endswith(".xlsx"):
                    raise ErreurClasseur("Choisis un fichier .xlsx.")
                appli.FICHIERS.mkdir(exist_ok=True)
                cible = appli.FICHIERS / nom
                appli.recevoir_plan(envoi, cible)
                appli.choisir_fichier(cible)
                flash(f"Fichier chargé : {nom}. C'est une copie : ton fichier d'origine n'est pas modifié.", "ok")
            else:
                chemin = Path(request.form.get("chemin", "").strip().strip('"'))
                if chemin.suffix.lower() != ".xlsx":
                    raise ErreurClasseur("Indique le chemin complet d'un fichier .xlsx.")
                appli.choisir_fichier(chemin)
                flash(f"Fichier ouvert : {chemin.name}.", "ok")
            return redirect(url_for("accueil"))
        except ErreurClasseur as e:
            flash(str(e), "erreur")
    actuel = appli.fichier_actuel()
    nb = len(classeur.sauvegardes(appli.SAUVEGARDES, actuel.stem)) if actuel else 0
    return render_template("fichier.html", chemin=actuel, existe=bool(actuel and actuel.is_file()), nb_sauvegardes=nb)
