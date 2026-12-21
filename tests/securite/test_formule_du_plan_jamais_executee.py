import pytest

from tresora.classeur import _arith


@pytest.mark.parametrize("expr", ["__import__('os').system('calc')", "2**999999", "open('x')", "a+1", "[1]*9", "1 if 1 else 2"])
def test_formule_du_plan_jamais_executee(expr):
    with pytest.raises((ValueError, SyntaxError)):
        _arith(expr)
