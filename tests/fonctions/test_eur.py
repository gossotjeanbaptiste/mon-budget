import tresora.app as appli


def test_eur():
    assert appli.eur(None) == "—" and appli.eur(1234.5) == "1 234,50 €" and appli.eur(-3) == "−3,00 €" and appli.eur(-0.001) == "0,00 €"
