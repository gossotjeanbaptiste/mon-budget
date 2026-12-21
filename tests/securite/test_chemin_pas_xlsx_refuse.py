import tresora.app as appli
from aides import texte


def test_chemin_pas_xlsx_refuse(plan, client):
    rep = client.post("/fichier", data={"csrf": client.jeton, "chemin": "C:\\Windows\\win.ini"}, follow_redirects=True)
    assert "fichier .xlsx" in texte(rep) and appli.lire_config()["fichier"] == str(plan)
