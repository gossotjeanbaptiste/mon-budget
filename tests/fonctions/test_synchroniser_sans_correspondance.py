from aides import etat_avec_compte, texte


def test_synchroniser_sans_correspondance(plan, client):
    etat_avec_compte(plan="")
    assert "Choisis d'abord" in texte(client.post("/banques/synchroniser", data={"csrf": client.jeton}, follow_redirects=True))
