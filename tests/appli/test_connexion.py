import pytest

import tresora.app as appli


@pytest.mark.sans_connexion_auto
def test_connexion(tmp_path, monkeypatch):
    monkeypatch.setattr(appli, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr("time.sleep", lambda s: None)
    cl = appli.app.test_client()
    assert cl.get("/operations").headers["Location"].endswith("/connexion")  # tout passe par la connexion
    page = cl.get("/connexion").get_data(as_text=True)
    assert "Créer le mot de passe" in page and 'class="intro"' in page
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    assert "pas identiques" in cl.post("/connexion", data={"csrf": jeton, "mot_de_passe": "secret123", "confirmation": "autre1234"}).get_data(as_text=True)
    assert cl.post("/connexion", data={"csrf": jeton, "mot_de_passe": "secret123", "confirmation": "secret123"}).status_code == 302
    assert "secret123" not in appli.CONFIG.read_text(encoding="utf-8")  # seule une empreinte est gardée
    assert cl.get("/fichier").status_code == 200
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    cl.post("/deconnexion", data={"csrf": jeton})
    assert cl.get("/fichier").status_code == 302
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    assert "Se connecter" in cl.get("/connexion").get_data(as_text=True)
    assert "incorrect" in cl.post("/connexion", data={"csrf": jeton, "mot_de_passe": "mauvais00"}).get_data(as_text=True)
    assert cl.post("/connexion", data={"csrf": jeton, "mot_de_passe": "secret123"}).status_code == 302
    assert cl.get("/fichier").status_code == 200
