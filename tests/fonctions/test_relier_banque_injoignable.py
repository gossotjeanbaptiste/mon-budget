from tresora import banques
import tresora.app as appli
from aides import texte


def test_relier_banque_injoignable(plan, client, monkeypatch):
    etat = banques.charger(appli.BANQUES)
    etat["liste"] = {"CIC": 3600}
    banques.enregistrer(appli.BANQUES, etat)

    def demarrer(*a):
        raise banques.ErreurBanque("Impossible de joindre Enable Banking.")
    monkeypatch.setattr(banques, "demarrer", demarrer)
    rep = client.post("/banques/relier", data={"csrf": client.jeton, "banque": "CIC"}, follow_redirects=True)
    assert "Impossible de joindre" in texte(rep)
