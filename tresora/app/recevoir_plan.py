import os
import tempfile

from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli


def recevoir_plan(envoi, cible):
    """Range un plan envoyé dans cible : vérifié d'abord, et l'ancienne copie du même nom est sauvegardée."""
    fd, tmp = tempfile.mkstemp(suffix=".xlsx", dir=cible.parent)
    os.close(fd)
    try:
        envoi.save(tmp)
        Classeur(tmp)  # un fichier illisible ne remplace rien
        if cible.exists():
            classeur.sauvegarder(cible, appli.SAUVEGARDES)
        classeur.remplacer(tmp, cible)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
