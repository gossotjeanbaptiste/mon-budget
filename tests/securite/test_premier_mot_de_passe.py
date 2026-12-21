import pytest

import tresora.app as appli
from aides import texte


@pytest.mark.sans_connexion_auto
def test_premier_mot_de_passe(client):
    assert "au moins 8" in texte(client.post("/connexion", data={"csrf": client.jeton, "mot_de_passe": "court", "confirmation": "court"}))
    assert "mot_de_passe" not in appli.lire_config()
    assert client.post("/connexion", data={"csrf": client.jeton, "mot_de_passe": "bonmotdepasse",
                                           "confirmation": "bonmotdepasse"}).status_code == 302
    assert appli.lire_config()["mot_de_passe"].startswith(("scrypt:", "pbkdf2:"))  # empreinte lente, pas le mot de passe
