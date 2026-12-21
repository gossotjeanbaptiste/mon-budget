import ast

from tresora import classeur


def _arith(expr):
    """Évalue sans risque une formule simple comme =70*12 ou =15+20."""
    return float(classeur._evaluer(ast.parse(expr, mode="eval")))
