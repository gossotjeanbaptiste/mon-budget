import pytest

import tresora.app as appli


@pytest.mark.sans_connexion_auto
def test_connexion_change_la_session(client):
    from werkzeug.security import generate_password_hash
    appli.ecrire_config(mot_de_passe=generate_password_hash("bonmotdepasse"))
    avant = client.jeton
    assert client.post("/connexion", data={"csrf": avant, "mot_de_passe": "bonmotdepasse"}).status_code == 302
    with client.session_transaction() as s:
        assert s["connecte"] is True and s.get("csrf") != avant  # session neuve : un vieux cookie volé ne sert plus
