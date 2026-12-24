from tresora import classeur


def departs_synthese(cl):
    """Soldes au 1er janvier d'un plan 2026 : soldes en banque recopiés dans Synthèse, moins les opérations débitées.
    Justes seulement si ces soldes ont été recopiés après la dernière opération."""
    ops = classeur.operations(cl)
    banque = {k: classeur.valeur(cl, "Synthèse", f"E{r}") for k, r in (("Livret jeune", 18), ("Compte courant", 19), ("Livret A", 20))}
    return {k: round(banque[k] - sum(o["montant"] for o in ops if o["compte"] == k and not classeur._en_attente(o)), 2)
            for k in classeur.COMPTES}
