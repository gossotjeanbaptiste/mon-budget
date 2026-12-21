import pytest

from tresora import banques


def test_redirection_vers_la_banque_https_seulement(monkeypatch):
    for url in ("http://pirate.example", "javascript:alert(1)", "", None):
        monkeypatch.setattr(banques, "appel", lambda *a, url=url, **k: {"url": url})
        with pytest.raises(banques.ErreurBanque):
            banques.demarrer("app", "cle", "Banque", "FR", "etat", "https://127.0.0.1/r", 3600)
    monkeypatch.setattr(banques, "appel", lambda *a, **k: {"url": "https://banque.example/auth"})
    assert banques.demarrer("app", "cle", "Banque", "FR", "etat", "https://127.0.0.1/r", 3600) == "https://banque.example/auth"
