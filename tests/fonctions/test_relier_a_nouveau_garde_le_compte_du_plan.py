from tresora import banques
import tresora.app as appli
from aides import etat_avec_compte, texte


def test_relier_a_nouveau_garde_le_compte_du_plan(plan, client, monkeypatch):
    """Tous les 180 jours, la banque donne un nouvel identifiant au même compte : rien n'est proposé une 2e fois."""
    etat_avec_compte()
    t = {"entry_reference": "a", "status": "BOOK", "booking_date": "2026-03-01", "transaction_amount": {"amount": "-12.5"}}
    monkeypatch.setattr(banques, "transactions", lambda *a: [t])
    monkeypatch.setattr(banques, "solde", lambda *a: 1.0)
    synchro = lambda: texte(client.post("/banques/synchroniser", data={"csrf": client.jeton}, follow_redirects=True))  # noqa: E731
    assert "1 nouvelle à valider" in synchro()
    cle = banques.charger(appli.BANQUES)["a_valider"][0]["cle"]
    client.post("/banques/valider", data={"csrf": client.jeton, "action": "ignorer", "choix": cle})
    avant = banques.charger(appli.BANQUES)["comptes"]["u1"]
    for uid in ("u2", "u3"):
        monkeypatch.setattr(banques, "ouvrir_session", lambda *a, uid=uid: {uid: {"nom": "Compte chèques", "fin": "1234", "banque": "CIC",
                                                                                 "jusqua": "", "plan": "", "solde": None}})
        with client.session_transaction() as s:
            s["banque_etat"] = "e"
        rep = client.post("/banques/coller", data={"csrf": client.jeton, "adresse": "https://127.0.0.1:8765/banques/retour?state=e&code=c"},
                          follow_redirects=True)
        assert "1 compte relié" in texte(rep)
        comptes = banques.charger(appli.BANQUES)["comptes"]
        assert list(comptes) == [uid] and comptes[uid]["id"] == "u1"
        assert all(comptes[uid][k] == avant[k] for k in ("plan", "reprises", "historique"))
        assert "0 nouvelle à valider" in synchro()
