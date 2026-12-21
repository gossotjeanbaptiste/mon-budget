import pytest

import tresora.app as appli
from aides import connecter, horloge, texte


@pytest.mark.sans_connexion_auto
def test_verrouillage_apres_15_minutes(plan, client, monkeypatch):
    h = horloge(monkeypatch)
    connecter(client, h)
    appli.CLE["pem"] = "cle en clair"
    h[0] += 14 * 60
    assert client.get("/").status_code == 200  # 14 minutes : encore ouvert
    h[0] += 14 * 60
    assert client.get("/operations").status_code == 200  # chaque page vue remet le compteur à zéro
    h[0] += 15 * 60 + 1
    rep = client.get("/")
    assert rep.status_code == 302 and rep.headers["Location"].endswith("/connexion")
    assert appli.CLE["pem"] == ""  # la clé bancaire est oubliée aussi
    assert "verrouillé après 15 minutes sans activité" in texte(client.get("/connexion"))
    assert "verrouillé" not in texte(client.get("/connexion"))  # le message ne s'affiche qu'une fois
