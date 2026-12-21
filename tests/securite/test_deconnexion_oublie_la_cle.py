import tresora.app as appli


def test_deconnexion_oublie_la_cle(client):
    appli.CLE["pem"] = "cle en clair"
    client.post("/deconnexion", data={"csrf": client.jeton})
    assert appli.CLE["pem"] == ""
