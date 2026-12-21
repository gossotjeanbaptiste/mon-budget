from tresora import classeur


def _point(d, moi, total, comptes):
    """Un point de la courbe : (date, à moi, total, puis un solde par compte dans l'ordre de COMPTES), arrondis au centime."""
    return (d, round(moi, 2), round(total, 2), *(round(comptes[k], 2) for k in classeur.COMPTES))
