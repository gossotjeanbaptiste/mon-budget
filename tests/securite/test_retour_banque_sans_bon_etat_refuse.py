from tresora import banques
from aides import texte


def test_retour_banque_sans_bon_etat_refuse(plan, client, monkeypatch):
    appels = []
    coller = lambda args: client.post("/banques/coller", data={  # noqa: E731
        "csrf": client.jeton, "adresse": f"https://127.0.0.1:8765/banques/retour?{args}"}, follow_redirects=True)
    monkeypatch.setattr(banques, "ouvrir_session", lambda *a: appels.append(a) or {})
    with client.session_transaction() as s:
        s["banque_etat"] = "attendu"
    for args in ("state=autre&code=c", "code=c", "state=attendu", ""):
        assert "inattendue" in texte(coller(args)), args
    assert appels == []
    rep = coller("state=attendu&code=c")
    assert appels and "0 compte relié" in texte(rep)
    with client.session_transaction() as s:
        assert "banque_etat" not in s  # un état ne sert qu'une fois
    assert "inattendue" in texte(coller("state=attendu&code=c"))
