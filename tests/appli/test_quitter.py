import tresora.app as appli


def test_quitter(monkeypatch):
    arrets = []
    monkeypatch.setattr("threading.Timer", lambda delai, f, args: type("T", (), {"start": lambda s: arrets.append(f)})())
    cl = appli.app.test_client()
    cl.get("/connexion")
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    assert cl.post("/quitter").status_code == 400  # sans jeton : refusé
    rep = cl.post("/quitter", data={"csrf": jeton})
    assert "Trésora est fermé" in rep.get_data(as_text=True) and arrets == [appli.os._exit]
