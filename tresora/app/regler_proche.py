from flask import flash
from flask import redirect
from flask import request
from flask import url_for

import tresora.app as appli


@appli.app.post("/reglages/proche")
def regler_proche():
    nom = " ".join((request.form.get("proche") or "").split())[:40]
    appli.ecrire_config(proche=nom)
    flash(f"L'argent mis à part sera affiché « pour {nom or 'un proche'} ».", "ok")
    return redirect(url_for("fichier"))
