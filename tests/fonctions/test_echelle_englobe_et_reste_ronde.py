import pytest

import tresora.app as appli


@pytest.mark.parametrize("bas, haut", [(0, 10), (0, 1234), (-50, 80), (0.5, 0.9), (-1e6, 1e6)])
def test_echelle_englobe_et_reste_ronde(bas, haut):
    pas, b, h = appli.echelle(bas, haut)
    assert b <= bas and h >= haut and (h - b) / pas <= 5.0001
    assert round(pas / 10 ** __import__("math").floor(__import__("math").log10(pas)), 6) in (1, 2, 2.5, 5)
