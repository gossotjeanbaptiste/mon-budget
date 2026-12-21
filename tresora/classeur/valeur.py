import re

from tresora import classeur


def valeur(cl, feuille, cellule, prof=0):
    """Valeur d'une cellule : nombre, formule simple, renvoi vers une autre cellule, sinon valeur calculée par Excel."""
    v = cl.wb[feuille][cellule].value
    if isinstance(v, str) and v.startswith("=") and prof < 10:
        ref = re.fullmatch(r"=(?:'?([^'!]+)'?!)?\$?([A-Z]+)\$?(\d+)", v.strip())
        if ref:
            return classeur.valeur(cl, ref.group(1) or feuille, ref.group(2) + ref.group(3), prof + 1)
        try:
            return classeur._arith(v[1:])
        except (ValueError, SyntaxError, ZeroDivisionError):
            return classeur.nombre(cl.cache[feuille][cellule].value)
    return classeur.nombre(v)
