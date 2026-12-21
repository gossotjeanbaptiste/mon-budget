def _abscisse(d, debut, nb, G, W):
    """Position horizontale du jour d : de G (debut) à W (debut + nb jours), bornée au graphique."""
    return G + (W - G) * min(max((d - debut).days, 0), nb) / nb
