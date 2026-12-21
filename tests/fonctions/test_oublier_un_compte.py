from tresora import banques
import tresora.app as appli
from aides import etat_avec_compte, texte


def test_oublier_un_compte(plan, client):
    etat_avec_compte()
    assert "n'est plus relié" in texte(client.post("/banques/oublier/u1", data={"csrf": client.jeton}, follow_redirects=True))
    assert banques.charger(appli.BANQUES)["comptes"] == {}
    assert client.post("/banques/oublier/inconnu", data={"csrf": client.jeton}).status_code == 302
