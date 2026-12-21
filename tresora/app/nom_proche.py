import tresora.app as appli


def nom_proche():
    """Personne pour qui une partie de l'argent est mise à part (« À exclure ? » dans l'Excel)."""
    return appli.lire_config().get("proche") or "un proche"
