import io
import pytest
import urllib.error

from tresora import banques


@pytest.mark.parametrize("code, corps, message", [
    (401, b"{}", "expiré"), (400, b'{"error": "EXPIRED_SESSION"}', "expiré"),
    (403, b'{"message": "Application is not active"}', "pas encore active"),
    (422, b'{"error": "WRONG_TRANSACTIONS_PERIOD"}', "aussi loin"), (429, b"{}", "limite"),
    (500, b"pas du json", "refusé la demande \\(500\\) : sans détail")])
def test_appel_erreurs_lisibles(monkeypatch, cle_texte, code, corps, message):
    def urlopen(req, timeout):
        raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(corps))
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    with pytest.raises(banques.ErreurBanque, match=message):
        banques.appel("GET", "/x", "app", cle_texte)
