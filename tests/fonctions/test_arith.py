import pytest

from tresora.classeur import _arith


@pytest.mark.parametrize("expr, attendu", [("70*12", 840.0), ("15+20", 35.0), ("-3", -3.0), ("10/4", 2.5), ("(1+2)*3", 9.0)])
def test_arith(expr, attendu):
    assert _arith(expr) == attendu
