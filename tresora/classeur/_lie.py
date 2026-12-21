def _lie(nom, o):
    """L'opération o concerne la ligne prévue nom (son nom est dans le libellé)."""
    return nom.lower() in o["libelle"].lower()
