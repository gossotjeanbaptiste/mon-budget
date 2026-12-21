from tresora import classeur


def modifier(cl, r, op):
    classeur._verifier_ligne(cl, r)
    classeur._ecrire(cl, r, op)
