import tresora.app as appli


def test_nom_du_proche(plan, client):
    client.post("/reglages/proche", data={"csrf": client.jeton, "proche": "  Maman   chérie " + "x" * 60})
    nom = appli.lire_config()["proche"]
    assert nom.startswith("Maman chérie") and len(nom) == 40
    assert appli.nom_proche() == nom
    client.post("/reglages/proche", data={"csrf": client.jeton, "proche": ""})
    assert appli.nom_proche() == "un proche"
