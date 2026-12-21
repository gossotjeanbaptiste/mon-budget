from aides import texte


def test_refus_de_la_banque(plan, client):
    rep = client.get("/banques/retour?error=access_denied&error_description=Annulé", follow_redirects=True)
    assert "La banque n'a pas donné l'accès : Annulé." in texte(rep)
