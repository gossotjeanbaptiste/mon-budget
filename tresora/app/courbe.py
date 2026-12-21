from datetime import date
from datetime import timedelta

from tresora.classeur import MOIS
import tresora.app as appli


def courbe(evolution, annee, cols=(1, 2), W=640, H=240, periode="an", axes=True):
    """Courbes en escalier des colonnes cols de evolution sur la période (fenêtre qui finit à fin_courbe).
    L'échelle suit les valeurs de la fenêtre ; aire sous la première courbe ; zones de survol pour l'infobulle."""
    G, B, T = (56, 24, 12) if axes else (0, 2, 2)
    fin = appli.fin_courbe(evolution, annee)
    jours = appli.PERIODES.get(periode, appli.PERIODES["an"])[1]
    debut = date(annee, 1, 1) if jours is None else max(date(annee, 1, 1), fin - timedelta(days=jours))
    # La fenêtre commence avec le solde « reporté » du dernier point avant son début.
    avant = [p for p in evolution if p[0] <= debut]
    pts = [(debut, *avant[-1][1:])] + [p for p in evolution if debut < p[0] <= fin]
    if jours is None:
        fin_x = date(annee, 12, 31)  # sur l'année, l'axe va jusqu'à fin décembre
    else:
        fin_x = fin
    nb = max((fin_x - debut).days, 1)
    vals = [p[i] for p in pts for i in cols]
    bas, haut = min(vals), max(vals)
    marge = max((haut - bas) * 0.08, 5)  # jamais une échelle plate (log10(0))
    pas, bas, haut = appli.echelle(bas - marge, haut + marge)
    x = lambda d: G + (W - G) * min(max((d - debut).days, 0), nb) / nb  # noqa: E731
    y = lambda v: T + (H - T - B) * (haut - v) / (haut - bas)  # noqa: E731

    def trace(i):
        d = f"M{x(pts[0][0]):.1f},{y(pts[0][i]):.1f}"
        for p in pts[1:]:
            d += f"H{x(p[0]):.1f}V{y(p[i]):.1f}"
        return d + f"H{x(fin):.1f}"

    zones = []
    for k, p in enumerate(pts):
        x0, x1 = x(p[0]), x(pts[k + 1][0]) if k + 1 < len(pts) else x(fin) + 2
        zones.append({"x": x0, "w": max(x1 - x0, 2), "p": p, "ys": [y(p[i]) for i in cols], "date": p[0].strftime("%d/%m/%Y")})

    if (fin_x - debut).days <= 45:
        reperes = [{"cx": x(debut + timedelta(days=k)), "court": (debut + timedelta(days=k)).strftime("%d/%m")}
                   for k in range(0, nb + 1, 7)]
    else:
        reperes = [{"cx": x(date(annee, i + 1, 15)), "court": appli.court(n)} for i, n in enumerate(MOIS)
                   if debut <= date(annee, i + 1, 15) <= fin_x]
    reperes = [m for m in reperes if G + 16 <= m["cx"] <= W - 16]  # pas d'étiquette coupée au bord
    t0 = trace(cols[0])
    return {"W": W, "H": H, "G": G, "B": B, "T": T, "lignes": appli.graduations(pas, bas, haut, y) if axes else [],
            "zero": y(0), "traces": [trace(i) for i in cols], "aire": f"{t0}V{H - B:.1f}H{x(pts[0][0]):.1f}Z",
            "zones": zones, "mois": reperes if axes else [], "bouts": [(x(fin), y(pts[-1][i])) for i in cols],
            "debut": pts[0], "fin": pts[-1],
            "variations": [round(pts[-1][i] - pts[0][i], 2) for i in cols]}
