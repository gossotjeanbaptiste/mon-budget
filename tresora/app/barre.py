def barre(x, base, bout, bw):
    """Barre de largeur bw posée sur la ligne base, arrondie (4 px) du côté bout."""
    if abs(bout - base) < 1:
        bout = base - 1 if bout <= base else base + 1
    s = 1 if bout > base else -1
    r = min(4, abs(bout - base) / 2, bw / 2)
    return (f"M{x:.1f},{base:.1f}V{bout - s * r:.1f}q0,{s * r:.1f} {r:.1f},{s * r:.1f}h{bw - 2 * r:.1f}"
            f"q{r:.1f},0 {r:.1f},{-s * r:.1f}V{base:.1f}z")
