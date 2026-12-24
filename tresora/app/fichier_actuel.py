from pathlib import Path

import tresora.app as appli


def fichier_actuel():
    """Le plan choisi sur la page Fichier, même introuvable, ou None : Trésora n'en cherche jamais un tout seul."""
    f = appli.lire_config().get("fichier")
    return Path(f) if f else None
