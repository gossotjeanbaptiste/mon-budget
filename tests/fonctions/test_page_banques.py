from aides import etat_avec_compte, texte


def test_page_banques(plan, client):
    etat_avec_compte()
    page = texte(client.get("/banques"))
    assert "Compte chèques" in page and "1234" in page and "https://127.0.0.1:8765/banques/retour" in page
