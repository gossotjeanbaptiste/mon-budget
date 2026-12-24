import pytest

import tresora.app as appli
from aides import texte


@pytest.mark.sans_connexion_auto
def test_reglages_abimes_ne_rouvrent_pas_tresora(client):
    abime = '{"mot_de_passe": "scrypt:xx", "fich'
    appli.CONFIG.write_text(abime, encoding="utf-8")
    rep = client.get("/connexion")
    assert rep.status_code == 500 and "fichier de réglages est illisible" in texte(rep)
    rep = client.post("/connexion", data={"csrf": client.jeton, "mot_de_passe": "nouveaumdp", "confirmation": "nouveaumdp"})
    assert rep.status_code == 500 and appli.CONFIG.read_text(encoding="utf-8") == abime  # pas de nouveau mot de passe, rien d'effacé
