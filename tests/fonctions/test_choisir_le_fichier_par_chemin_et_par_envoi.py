import io

import tresora.app as appli
from aides import plan_essai, texte


def test_choisir_le_fichier_par_chemin_et_par_envoi(plan, client, tmp_path):
    autre = plan_essai(tmp_path / "Autre.xlsx", annee=2026)
    assert "Fichier ouvert : Autre.xlsx" in texte(client.post("/fichier", data={"csrf": client.jeton, "chemin": f'"{autre}"'},
                                                              follow_redirects=True))
    assert appli.fichier_actuel() == autre
    rep = client.post("/fichier", data={"csrf": client.jeton, "envoi": (io.BytesIO(plan.read_bytes()), "Mon plan.xlsx")},
                      follow_redirects=True)
    assert "C'est une copie" in texte(rep) and appli.fichier_actuel() == appli.FICHIERS / "Mon_plan.xlsx"
    assert plan.read_bytes() == (appli.FICHIERS / "Mon_plan.xlsx").read_bytes()
    assert "introuvable" in texte(client.post("/fichier", data={"csrf": client.jeton, "chemin": str(tmp_path / "x.xlsx")},
                                              follow_redirects=True))
