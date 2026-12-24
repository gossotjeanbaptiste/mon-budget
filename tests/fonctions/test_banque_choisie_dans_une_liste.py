import tresora.app as appli
from aides import texte
from tresora import banques


def test_banque_choisie_dans_une_liste(plan, client):
    appli.CLE["pem"] = "cle"
    appli.BANQUES.mkdir()
    (appli.BANQUES / "cle.pem").write_bytes(b"x")
    etat = banques.charger(appli.BANQUES)
    etat |= {"app_id": "app", "liste": {"Revolut": 1, "BNP Paribas": 1, "Crédit \"Test\" & Cie": 1}}
    banques.enregistrer(appli.BANQUES, etat)
    page = texte(client.get("/banques"))
    menu = page.split('<select name="banque"')[1].split("</select>")[0]
    assert menu.index(">BNP Paribas<") < menu.index('>Crédit "Test" & Cie<') < menu.index(">Revolut<")  # toutes, triées
    assert '<option value="">Choisis ta banque</option>' in menu and "<datalist" not in page
