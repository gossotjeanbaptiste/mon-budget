from tresora import classeur


def _verifier_ligne(cl, r):
    r0, r1 = classeur.bornes(cl)
    if not r0 < r <= r1:
        raise classeur.ErreurClasseur("Cette opération n'existe plus : recharge la page.")
