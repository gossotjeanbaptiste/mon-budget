from tresora import classeur


def _debites(cl):
    """Somme des opérations débitées de chaque compte."""
    ops = [o for o in classeur.operations(cl) if not classeur._en_attente(o)]
    return {k: round(sum(o["montant"] for o in ops if o["compte"] == k), 2) for k in classeur.COMPTES}
