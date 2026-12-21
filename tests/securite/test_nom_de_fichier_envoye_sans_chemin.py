import io

import tresora.app as appli


def test_nom_de_fichier_envoye_sans_chemin(plan, client):
    contenu = plan.read_bytes()
    rep = client.post("/fichier", data={"csrf": client.jeton, "envoi": (io.BytesIO(contenu), "../../../Windows/pirate.xlsx")})
    assert rep.status_code == 302
    envoyes = list(appli.FICHIERS.iterdir())
    assert [f.name for f in envoyes] == ["Windows_pirate.xlsx"] and envoyes[0].parent == appli.FICHIERS
