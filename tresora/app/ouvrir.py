from flask import flash

from tresora.classeur import Classeur
from tresora.classeur import ErreurClasseur
import tresora.app as appli


def ouvrir():
    try:
        return Classeur(appli.fichier_actuel())
    except ErreurClasseur as e:
        flash(str(e), "erreur")
        return None
