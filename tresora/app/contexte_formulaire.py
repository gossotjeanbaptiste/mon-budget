from tresora.classeur import COMPTES


def contexte_formulaire(c):
    return {"comptes": COMPTES, "categories": c.categories(), "annee": c.annee(),
            "prevu_manuel": not c.prevu_calcule(), "col_prevu": c.col_prevu}
