import pytest

from tresora import banques


@pytest.mark.parametrize("s, attendu", [("12,50", 12.5), ("-1 234,56 €", -1234.56), ("1.234,56", 1234.56), ("1,234.56", 1234.56),
                                         ("+3", 3.0), ("12 EUR", 12.0), ("\u00a05,00", 5.0), ("", None), ("abc", None), (None, None)])
def test_montant(s, attendu):
    assert banques._montant(s) == attendu
