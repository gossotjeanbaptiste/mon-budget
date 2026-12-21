from flask import flash
from flask import redirect
from flask import url_for

from tresora import banques
from tresora.classeur import ErreurClasseur


def action_banque(fonction):
    """Lance une action sur la page Banques ; une erreur s'affiche sans rien perdre de l'état."""
    try:
        if message := fonction():
            flash(message, "ok")
    except (banques.ErreurBanque, ErreurClasseur) as e:
        flash(str(e), "erreur")
    return redirect(url_for("page_banques"))
