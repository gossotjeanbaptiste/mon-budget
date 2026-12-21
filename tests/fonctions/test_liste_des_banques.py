from tresora import banques
import tresora.app as appli
from aides import texte


def test_liste_des_banques(plan, client, monkeypatch):
    monkeypatch.setattr(banques, "liste_banques", lambda app_id, cle: {"CIC": 7776000, "BNP": 15552000})
    assert "2 banques trouvées" in texte(client.post("/banques/liste", data={"csrf": client.jeton}, follow_redirects=True))
    assert banques.charger(appli.BANQUES)["liste"]["CIC"] == 7776000
