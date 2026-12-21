def _colonne(noms, *mots):
    """Numéro de la première colonne dont le titre (normalisé) commence par un des mots ; None si aucune."""
    return next((j for j, n in enumerate(noms) for m in mots if n.startswith(m)), None)
