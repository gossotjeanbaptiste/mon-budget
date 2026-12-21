from functools import partial

import tresora.app as appli


def graphique(mois):
    """Géométrie du graphique en barres (rentrées / dépenses par mois), calculée ici pour un SVG sans JavaScript."""
    W, H, G, B, T = 640, 240, 48, 24, 10
    pas, bas, sommet = appli.echelle(0, max([10.0] + [max(m["entree"], m["sortie"]) for m in mois]))
    y = partial(appli._ordonnee, T=T, H=H, B=B, bas=0, haut=sommet)
    cw = (W - G) / 12
    bw = min(18, cw / 2 - 4)
    barres = []
    for i, m in enumerate(mois):
        cx = G + cw * i + cw / 2
        for x, v, cls in ((cx - bw - 1, m["entree"], "fill-blue-600 dark:fill-blue-500"), (cx + 1, m["sortie"], "fill-orange-500 dark:fill-orange-600")):
            if v > 0:
                barres.append({"d": appli.barre(x, y(0), y(v), bw), "cls": cls})
    zones = [{"x": G + cw * i, "w": cw, "cx": G + cw * i + cw / 2, "nom": m["nom"],
              "court": appli.court(m["nom"]), "entree": m["entree"], "sortie": m["sortie"]}
             for i, m in enumerate(mois)]
    return {"W": W, "H": H, "G": G, "B": B, "T": T, "barres": barres, "lignes": appli.graduations(pas, bas, sommet, y), "zones": zones}
