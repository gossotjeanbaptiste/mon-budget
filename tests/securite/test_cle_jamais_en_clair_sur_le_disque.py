import io

import tresora.app as appli
from aides import pem_rsa, texte


def test_cle_jamais_en_clair_sur_le_disque(plan, client):
    pem = pem_rsa()
    rep = client.post("/banques/reglages", data={"csrf": client.jeton, "app_id": "app", "mot_de_passe": "motdepasse",
                                                 "cle": (io.BytesIO(pem), "cle.pem")}, follow_redirects=True)
    assert "enregistrés" in texte(rep)
    sur_disque = (appli.BANQUES / "cle.pem").read_bytes()
    assert b"ENCRYPTED PRIVATE KEY" in sur_disque and pem not in sur_disque
    assert appli.CLE["pem"]  # ouverte en mémoire
    for f in appli.BANQUES.iterdir():  # ni l'état ni un autre fichier ne contient la clé en clair
        assert pem.splitlines()[1] not in f.read_bytes()
