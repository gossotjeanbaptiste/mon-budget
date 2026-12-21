import ast

from tresora import classeur


def _evaluer(n):
    """Nœud d'une formule simple : nombres, + - * / et signe ; tout le reste est refusé (ValueError)."""
    if isinstance(n, ast.Expression):
        return classeur._evaluer(n.body)
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
        return n.value
    if isinstance(n, ast.BinOp) and type(n.op) in classeur._OPS:
        return classeur._OPS[type(n.op)](classeur._evaluer(n.left), classeur._evaluer(n.right))
    if isinstance(n, ast.UnaryOp) and type(n.op) in classeur._OPS:
        return classeur._OPS[type(n.op)](classeur._evaluer(n.operand))
    raise ValueError
