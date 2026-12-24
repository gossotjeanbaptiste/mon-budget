from tresora import classeur


def departs_synthese(cl):
    """Soldes au 1er janvier d'un plan 2026 : soldes en banque recopiés dans Synthèse, moins les opérations débitées.
    Justes seulement si ces soldes ont été recopiés après la dernière opération."""
    debites = classeur._debites(cl)
    return {k: round(classeur.valeur(cl, "Synthèse", classeur.CASES_SOLDES[k]) - debites[k], 2) for k in classeur.COMPTES}
