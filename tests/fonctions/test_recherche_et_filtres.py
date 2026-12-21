from aides import texte


def test_recherche_et_filtres(plan, client):
    page = texte(client.get("/operations?q=lidl"))
    assert "−45,50 €" in page and "−10,99 €" not in page
    assert "Spotify" in texte(client.get("/operations?q=10,99"))  # le montant se cherche avec une virgule
    page = texte(client.get("/operations?mois=2"))
    assert "Spotify" in page and "Salaire janvier" not in page
    page = texte(client.get("/operations?qui=maman"))
    assert "Courses pour un proche" in page and "Lidl</" not in page
    assert client.get("/operations?mois=abc").status_code == 200
