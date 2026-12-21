import pytest

from aides import connecter, horloge


@pytest.mark.sans_connexion_auto
def test_reconnexion_apres_le_verrouillage(plan, client, monkeypatch):
    h = horloge(monkeypatch)
    connecter(client, h)
    h[0] += 20 * 60
    assert client.get("/").status_code == 302
    client.get("/connexion")
    with client.session_transaction() as s:
        client.jeton = s["csrf"]
    connecter(client, h)  # le compteur repart de la nouvelle connexion
    assert client.get("/").status_code == 200
