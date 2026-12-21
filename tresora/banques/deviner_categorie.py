from datetime import date

from tresora import banques


def deviner_categorie(libelle, ops_plan):
    """Catégorie de la dernière opération du plan qui partage le mot principal du libellé."""
    mot = banques._mot_cle(libelle)
    if not mot:
        return ""
    for o in sorted(ops_plan, key=lambda o: (o["date"] or date.min, o["ligne"]), reverse=True):
        if mot in banques._normal(o["libelle"]) and o["categorie"] != "Sans catégorie":
            return o["categorie"]
    return ""
