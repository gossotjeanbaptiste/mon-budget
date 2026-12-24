from aides import texte


def test_refus_de_la_banque(plan, client):
    adresse = "https://127.0.0.1:8765/banques/retour?error=access_denied&error_description=Annulé"
    rep = client.post("/banques/coller", data={"csrf": client.jeton, "adresse": adresse}, follow_redirects=True)
    assert "La banque n'a pas donné l'accès : Annulé." in texte(rep)
