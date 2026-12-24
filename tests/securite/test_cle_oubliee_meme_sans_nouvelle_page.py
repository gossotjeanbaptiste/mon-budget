import pytest

import tresora.app as appli
from aides import connecter, horloge


@pytest.mark.sans_connexion_auto
def test_cle_oubliee_meme_sans_nouvelle_page(plan, client, monkeypatch):
    connecter(client, horloge(monkeypatch))
    monkeypatch.setattr(appli, "INACTIVITE", 0.2)
    appli.CLE["pem"] = "cle en clair"
    assert client.get("/fichier").status_code == 200 and appli.CLE["pem"]
    appli.MINUTERIE["oubli"].join(5)  # plus aucune page demandée
    assert appli.CLE["pem"] == ""
