from tresora import classeur
from tresora.classeur import COMPTES


def contexte_formulaire(c):
    return {"comptes": COMPTES, "categories": classeur.categories(c), "annee": classeur.annee(c),
            "prevu_manuel": not classeur.prevu_calcule(c), "col_prevu": c.col_prevu}
