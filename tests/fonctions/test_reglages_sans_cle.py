from tresora import banques
import tresora.app as appli


def test_reglages_sans_cle(plan, client):
    client.post("/banques/reglages", data={"csrf": client.jeton, "app_id": "  mon-app  " + "x" * 100})
    assert banques.charger(appli.BANQUES)["app_id"] == ("mon-app  " + "x" * 100)[:64]
