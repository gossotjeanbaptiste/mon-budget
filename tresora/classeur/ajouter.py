import copy

from tresora import classeur


def ajouter(cl, op):
    r0, r1 = classeur.bornes(cl)
    if r1 == r0 + 1 and classeur._ligne_vide(cl, r1):
        r = r1  # le tableau neuf a une seule ligne vide : on la remplit
    else:
        r = r1 + 1
        for c in range(1, len(cl.entetes) + 1):
            src, dst = cl.ws.cell(r1, c), cl.ws.cell(r, c)
            dst._style = copy.copy(src._style)
            if src.data_type == "f":
                dst.value = src.value  # formules de tableau : pas de numéro de ligne dedans
        classeur._redimensionner(cl, r)
    classeur._ecrire(cl, r, op)
    return r
