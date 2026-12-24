from flask import flash
from flask import redirect
from flask import url_for

from tresora.classeur import ErreurClasseur
import tresora.app as appli


@appli.app.errorhandler(ErreurClasseur)
def erreur_classeur(e):
    """Un plan que la page n'a pas pu lire jusqu'au bout : on dit pourquoi, au lieu d'une page d'erreur."""
    flash(str(e), "erreur")
    return redirect(url_for("fichier"))
