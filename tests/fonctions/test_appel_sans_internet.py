import pytest
import urllib.error

from tresora import banques


def test_appel_sans_internet(monkeypatch, cle_texte):
    def urlopen(req, timeout):
        raise urllib.error.URLError("hors ligne")
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    with pytest.raises(banques.ErreurBanque, match="connexion internet"):
        banques.appel("GET", "/x", "app", cle_texte)
