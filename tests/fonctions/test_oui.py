from tresora.classeur import oui


def test_oui():
    assert oui("Oui") and oui(" oui ") and not oui("Non") and not oui(None)
