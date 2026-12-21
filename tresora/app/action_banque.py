from flask import flash
from flask import redirect
from flask import url_for

from tresora import banques
from tresora.classeur import ErreurClasseur


def action_banque(fonction, *args):
    """Lance une action sur la page Banques ; une erreur s'affiche sans rien perdre de l'état."""
    try:
        if message := fonction(*args):
            flash(message, "ok")
    except (banques.ErreurBanque, ErreurClasseur) as e:
        flash(str(e), "erreur")
    return redirect(url_for("page_banques"))
