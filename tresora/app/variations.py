from functools import partial

from tresora.classeur import MOIS
import tresora.app as appli


def variations(fins):
    """Barres « gagné / perdu » par mois, de part et d'autre de zéro (graphique étroit, d'où W plus petit)."""
    W, H, G, B, T = 380, 240, 48, 24, 10
    vals = [f["variation"] for f in fins]
    pas, bas, haut = appli.echelle(min([-10.0] + vals), max([10.0] + vals))
    y = partial(appli._ordonnee, T=T, H=H, B=B, bas=bas, haut=haut)
    cw = (W - G) / 12
    bw = min(24, cw - 8)
    barres = [{"d": appli.barre(G + cw * i + (cw - bw) / 2, y(0), y(f["variation"]), bw),
               "cls": "fill-blue-600 dark:fill-blue-500" if f["variation"] >= 0 else "fill-orange-500 dark:fill-orange-600",
               "neg": f["variation"] < 0}
              for i, f in enumerate(fins) if f["variation"]]
    zones = [{"x": G + cw * i, "w": cw, "cx": G + cw * i + cw / 2, "court": appli.court(n), "nom": n,
              "variation": fins[i]["variation"] if i < len(fins) else None} for i, n in enumerate(MOIS)]
    return {"W": W, "H": H, "G": G, "B": B, "T": T, "lignes": appli.graduations(pas, bas, haut, y), "zero": y(0),
            "barres": barres, "zones": zones}
