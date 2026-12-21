import pytest

from tresora import banques
import tresora.app as appli
from aides import pem_rsa, texte


def test_cle_mauvais_mot_de_passe(plan, client):
    (appli.BANQUES).mkdir()
    (appli.BANQUES / "cle.pem").write_bytes(banques.chiffrer_cle(pem_rsa(), "motdepasse"))
    rep = client.post("/banques/deverrouiller", data={"csrf": client.jeton, "mot_de_passe": "mauvais"}, follow_redirects=True)
    assert "incorrect" in texte(rep) and appli.CLE["pem"] == ""
    with pytest.raises(banques.ErreurBanque):
        banques.ouvrir_cle(appli.BANQUES, "")
