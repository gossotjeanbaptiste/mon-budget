import io

from tresora import banques
import tresora.app as appli
from aides import texte


def test_releve(plan, client):
    csv = "Date;Libellé;Montant\n01/03/2026;CARTE SPOTIFY;-10,99\n02/03/2025;VIEUX;-1\n".encode("cp1252")
    assert "Choisis le fichier" in texte(client.post("/banques/releve", data={"csrf": client.jeton, "compte": "Compte courant"},
                                                     follow_redirects=True))
    assert "Choisis le compte" in texte(client.post("/banques/releve", data={"csrf": client.jeton, "compte": "Pirate",
                                                                             "releve": (io.BytesIO(csv), "r.csv")}, follow_redirects=True))
    rep = client.post("/banques/releve", data={"csrf": client.jeton, "compte": "Compte courant", "releve": (io.BytesIO(csv), "r.csv")},
                      follow_redirects=True)
    assert "Relevé lu : 1 nouvelle à valider, 0 déjà dans le plan, 1 hors de 2026 ignorée." in texte(rep)
    assert banques.charger(appli.BANQUES)["a_valider"][0]["categorie"] == "Abonnements"
