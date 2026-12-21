from tresora import banques
import tresora.app as appli


def test_etat_banque_abime_ne_casse_rien(plan, client):
    appli.BANQUES.mkdir()
    (appli.BANQUES / "etat.json").write_text("{pas du json", encoding="utf-8")
    assert client.get("/banques").status_code == 200
    assert banques.charger(appli.BANQUES)["a_valider"] == []
