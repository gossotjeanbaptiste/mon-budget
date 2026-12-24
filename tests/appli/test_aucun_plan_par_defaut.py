from datetime import date

import tresora.app as appli
from aides import plan_essai, texte


def test_aucun_plan_par_defaut(client):
    nom = f"Plan Financier Janvier decembre {date.today().year}.xlsx"
    for dossier in (appli.DONNEES, appli.DONNEES.parent):
        plan_essai(dossier / nom)  # un plan est là, mais personne ne l'a choisi
    assert appli.fichier_actuel() is None
    for page in ("/", "/operations", "/banques"):
        assert client.get(page).headers["Location"].endswith("/fichier")
    page = texte(client.get("/fichier"))
    assert "Choisis d'abord ton plan Excel" in page and "Aucun plan choisi" in page and nom not in page
    assert client.get("/fichier/telecharger").status_code == 404
