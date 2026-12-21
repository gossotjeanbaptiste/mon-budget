import tresora.app as appli


def test_pas_de_mode_debug():
    assert not appli.app.debug and len(appli.app.secret_key) >= 32
