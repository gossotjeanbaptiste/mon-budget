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
            calculee = cl.cache[feuille][cellule].value
            if calculee is None:  # chaque écriture de Trésora efface les résultats gardés par Excel : mieux vaut le dire que lire 0
                raise classeur.ErreurClasseur(f"La case {cellule} de « {feuille} » contient une formule que Trésora ne sait pas calculer ({v}) : "
                                              "remplace-la par son résultat, ou ouvre puis enregistre le plan dans Excel.")
            return classeur.nombre(calculee)
    return classeur.nombre(v)
