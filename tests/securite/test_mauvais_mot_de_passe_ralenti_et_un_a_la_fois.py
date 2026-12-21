import pytest

import tresora.app as appli
from aides import texte


@pytest.mark.sans_connexion_auto
def test_mauvais_mot_de_passe_ralenti_et_un_a_la_fois(client, monkeypatch):
    from werkzeug.security import generate_password_hash
    appli.ecrire_config(mot_de_passe=generate_password_hash("bonmotdepasse"))
    pris = []
    monkeypatch.setattr("time.sleep", lambda s: pris.append(appli.VERROU_CONNEXION.locked()))
    rep = client.post("/connexion", data={"csrf": client.jeton, "mot_de_passe": "mauvais"})
    assert "incorrect" in texte(rep) and pris == [True]  # le délai se fait verrou pris : les essais en parallèle attendent
    with client.session_transaction() as s:
        assert not s.get("connecte")
