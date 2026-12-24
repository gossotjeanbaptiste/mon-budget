import tresora.app as appli
from aides import plan_essai, texte


def test_plan_choisi_introuvable(client):
    absent = appli.DONNEES / "ailleurs" / "plan.xlsx"
    plan_essai(appli.DONNEES / "plan.xlsx")
    appli.ecrire_config(fichier=str(absent))
    assert appli.fichier_actuel() == absent  # jamais remplacé par un autre
    assert client.get("/").headers["Location"].endswith("/fichier")
    assert f"{absent} : introuvable" in texte(client.get("/fichier"))
