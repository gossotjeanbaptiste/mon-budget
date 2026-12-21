from aides import texte


def test_ajout_rate_garde_la_saisie(plan, client):
    rep = client.post("/operations", data={"csrf": client.jeton, "date": "2025-01-01", "libelle": "Brouillon", "montant": "3",
                                           "compte": "Compte courant", "sens": "depense"}, follow_redirects=True)
    page = texte(rep)
    assert "La date doit être en 2026" in page and 'value="Brouillon"' in page
