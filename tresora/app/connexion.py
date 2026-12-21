from flask import redirect
from flask import render_template
from flask import request
from flask import session
from flask import url_for
from werkzeug.security import check_password_hash
from werkzeug.security import generate_password_hash
import secrets
import time

import tresora.app as appli


@appli.app.route("/connexion", methods=["GET", "POST"])
def connexion():
    empreinte_mdp = appli.lire_config().get("mot_de_passe")
    erreur = "Trésora s'est verrouillé après 15 minutes sans activité." if session.pop("verrouille", False) else ""
    if request.method == "POST":
        mdp = request.form.get("mot_de_passe", "")
        if not empreinte_mdp:  # premier lancement : on choisit le mot de passe
            if len(mdp) < 8:
                erreur = "Choisis un mot de passe d'au moins 8 caractères."
            elif mdp != request.form.get("confirmation", ""):
                erreur = "Les deux mots de passe ne sont pas identiques."
            else:
                appli.ecrire_config(mot_de_passe=generate_password_hash(mdp))
        else:
            with appli.VERROU_CONNEXION:  # un essai à la fois, même en parallèle : au plus un mauvais mot de passe par seconde
                if not check_password_hash(empreinte_mdp, mdp):
                    time.sleep(1)  # ralentit les essais au hasard
                    erreur = "Mot de passe incorrect."
        if not erreur:
            session.clear()  # nouvelle session : un ancien cookie ne sert à rien après la connexion
            session["connecte"] = True
            session["vu"] = appli.maintenant()
            return redirect(url_for("accueil"))
    return render_template("connexion.html", premier=not empreinte_mdp, erreur=erreur,
                           csrf=session.setdefault("csrf", secrets.token_hex(16)))
