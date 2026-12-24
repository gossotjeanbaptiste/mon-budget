import os

from tresora import classeur


def remplacer(tmp, chemin):
    """Met le fichier tmp à la place du plan, d'un coup (jamais à moitié écrit)."""
    try:
        os.replace(tmp, chemin)
    except PermissionError as e:
        raise classeur.ErreurClasseur("Le fichier est ouvert dans Excel : ferme-le, puis réessaie.") from e
