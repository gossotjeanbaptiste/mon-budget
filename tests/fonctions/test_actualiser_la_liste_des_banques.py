import tresora.app as appli
from aides import texte
from tresora import banques


def test_actualiser_la_liste_des_banques(plan, client, monkeypatch):
    appli.CLE["pem"] = "cle"
    appli.BANQUES.mkdir()
    (appli.BANQUES / "cle.pem").write_bytes(b"x")
    etat = banques.charger(appli.BANQUES)
    banques.enregistrer(appli.BANQUES, etat | {"app_id": "app", "liste": {"N26": 1}})
    page = texte(client.get("/banques"))
    assert 'form="actualiser-liste"' in page and 'action="/banques/liste" id="actualiser-liste"' in page
    monkeypatch.setattr(banques, "liste_banques", lambda app_id, cle: {"N26": 1, "Nickel": 1})
    client.post("/banques/liste", data={"csrf": client.jeton})
    assert '<option value="Nickel">' in texte(client.get("/banques"))

    def panne(app_id, cle):
        raise banques.ErreurBanque("Pas de connexion.")

    monkeypatch.setattr(banques, "liste_banques", panne)
    client.post("/banques/liste", data={"csrf": client.jeton})
    page = texte(client.get("/banques"))
    assert "Pas de connexion." in page and '<option value="Nickel">' in page  # en panne, l'ancienne liste reste
