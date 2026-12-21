import pytest

from tresora import banques
from aides import texte


def test_relier_une_banque_hors_liste(plan, client, monkeypatch):
    monkeypatch.setattr(banques, "demarrer", lambda *a: pytest.fail("ne doit pas appeler la banque"))
    rep = client.post("/banques/relier", data={"csrf": client.jeton, "banque": "Banque pirate"}, follow_redirects=True)
    assert "Choisis une banque dans la liste" in texte(rep)
