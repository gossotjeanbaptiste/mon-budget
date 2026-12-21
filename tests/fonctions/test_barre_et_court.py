import tresora.app as appli


def test_barre_et_court():
    assert appli.barre(0, 100, 100, 10).startswith("M0.0,100.0")  # hauteur nulle : barre de 1 px quand même
    assert appli.court("Janvier") == "Jan." and appli.court("Mai") == "Mai" and appli.court("Juin") == "Jui"
