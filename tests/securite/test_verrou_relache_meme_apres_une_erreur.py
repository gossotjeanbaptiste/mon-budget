import tresora.app as appli


def test_verrou_relache_meme_apres_une_erreur(plan, client):
    client.post("/operations", data={"csrf": client.jeton, "date": "pas une date"})
    client.post("/banques/valider", data={"csrf": client.jeton})
    assert not appli.VERROU_ECRITURE.locked()
