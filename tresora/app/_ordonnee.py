def _ordonnee(v, T, H, B, bas, haut):
    """Position verticale de la valeur v : haut en T (en haut), bas en H - B (au-dessus des étiquettes)."""
    return T + (H - T - B) * (haut - v) / (haut - bas)
