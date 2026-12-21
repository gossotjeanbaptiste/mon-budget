import io

import tresora.app as appli
from aides import texte


def test_envoi_pas_xlsx_refuse(plan, client):
    rep = client.post("/fichier", data={"csrf": client.jeton, "envoi": (io.BytesIO(b"MZ"), "virus.exe")}, follow_redirects=True)
    assert "Choisis un fichier .xlsx" in texte(rep) and not appli.FICHIERS.exists()
    rep = client.post("/fichier", data={"csrf": client.jeton, "envoi": (io.BytesIO(b"pas un zip"), "faux.xlsx")}, follow_redirects=True)
    assert "pas un classeur Excel lisible" in texte(rep)
    assert appli.lire_config()["fichier"] == str(plan)  # le fichier courant n'a pas changé
