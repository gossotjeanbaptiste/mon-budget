from tresora import banques
import tresora.app as appli
from aides import etat_avec_compte, texte


def test_relier_a_nouveau_garde_le_compte_du_plan(plan, client, monkeypatch):
    etat_avec_compte(plan="Livret A")
    monkeypatch.setattr(banques, "ouvrir_session", lambda *a: {"u2": {"nom": "Compte chèques", "fin": "1234", "banque": "CIC",
                                                                    "jusqua": "", "plan": "", "solde": None, "depuis": ""}})
    with client.session_transaction() as s:
        s["banque_etat"] = "e"
    assert "1 compte relié" in texte(client.get("/banques/retour?state=e&code=c", follow_redirects=True))
    comptes = banques.charger(appli.BANQUES)["comptes"]
    assert list(comptes) == ["u2"] and comptes["u2"]["plan"] == "Livret A"
