import json

from tresora import banques
from aides import Reponse


def test_appel_envoie_un_jeton_signe(monkeypatch, cle_texte):
    vu = {}

    def urlopen(req, timeout):
        vu.update(url=req.full_url, auth=req.get_header("Authorization"), methode=req.get_method(), corps=req.data, timeout=timeout)
        return Reponse(b'{"ok": 1}')
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    assert banques.appel("POST", "/auth", "app", cle_texte, corps={"a": 1}, params={"x": "y z"}) == {"ok": 1}
    assert vu["url"] == "https://api.enablebanking.com/auth?x=y+z" and vu["auth"].startswith("Bearer ey")
    assert vu["methode"] == "POST" and json.loads(vu["corps"]) == {"a": 1} and vu["timeout"] == 30
