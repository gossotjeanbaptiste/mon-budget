def _trace(pts, i, fin, x, y):
    """Chemin SVG en escalier de la colonne i des points pts, prolongé jusqu'au jour fin."""
    d = f"M{x(pts[0][0]):.1f},{y(pts[0][i]):.1f}"
    for p in pts[1:]:
        d += f"H{x(p[0]):.1f}V{y(p[i]):.1f}"
    return d + f"H{x(fin):.1f}"
