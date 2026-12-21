import ast

from tresora import classeur


def _arith(expr):
    """Évalue sans risque une formule simple comme =70*12 ou =15+20."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in classeur._OPS:
            return classeur._OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in classeur._OPS:
            return classeur._OPS[type(n.op)](ev(n.operand))
        raise ValueError
    return float(ev(ast.parse(expr, mode="eval")))
