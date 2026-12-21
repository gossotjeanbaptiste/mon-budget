from tresora import banques
import tresora.app as appli


def test_relier_redirige_vers_la_banque(plan, client, monkeypatch):
    etat = banques.charger(appli.BANQUES)
    etat["liste"] = {"CIC": 3600}
    banques.enregistrer(appli.BANQUES, etat)
    vu = {}
    monkeypatch.setattr(banques, "demarrer", lambda app_id, cle, nom, pays, e, retour, duree: vu.update(etat=e, nom=nom)
                        or "https://banque.example/a")
    rep = client.post("/banques/relier", data={"csrf": client.jeton, "banque": "CIC"})
    assert rep.headers["Location"] == "https://banque.example/a" and vu["nom"] == "CIC"
    with client.session_transaction() as s:
        assert s["banque_etat"] == vu["etat"] and len(vu["etat"]) >= 16
