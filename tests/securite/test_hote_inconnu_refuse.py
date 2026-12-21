import pytest

import tresora.app as appli


@pytest.mark.sans_connexion_auto
def test_hote_inconnu_refuse(plan):
    cl = appli.app.test_client()
    for url in ("/connexion", "/", "/banques", "/page-absente"):
        assert cl.get(url, headers={"Host": "pirate.example"}).status_code == 400, url  # DNS rebinding
    assert cl.post("/connexion", headers={"Host": "pirate.example:8765"}, data={"mot_de_passe": "x" * 9}).status_code == 400
    assert "mot_de_passe" not in appli.lire_config() and not appli.VERROU_ECRITURE.locked()
    assert cl.get("/connexion", headers={"Host": "127.0.0.1:8765"}).status_code == 200
    assert cl.get("/connexion", headers={"Host": "localhost:8765"}).status_code == 200
