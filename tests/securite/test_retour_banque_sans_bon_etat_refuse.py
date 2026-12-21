from tresora import banques
from aides import texte


def test_retour_banque_sans_bon_etat_refuse(plan, client, monkeypatch):
    appels = []
    monkeypatch.setattr(banques, "ouvrir_session", lambda *a: appels.append(a) or {})
    with client.session_transaction() as s:
        s["banque_etat"] = "attendu"
    for args in ("state=autre&code=c", "code=c", "state=attendu", ""):
        assert "inattendue" in texte(client.get(f"/banques/retour?{args}", follow_redirects=True)), args
    assert appels == []
    rep = client.post("/banques/coller", data={"csrf": client.jeton,
                                               "adresse": "https://127.0.0.1:8765/banques/retour?state=attendu&code=c"},
                      follow_redirects=True)
    assert appels and "0 compte relié" in texte(rep)
    with client.session_transaction() as s:
        assert "banque_etat" not in s  # un état ne sert qu'une fois
    assert "inattendue" in texte(client.get("/banques/retour?state=attendu&code=c", follow_redirects=True))
