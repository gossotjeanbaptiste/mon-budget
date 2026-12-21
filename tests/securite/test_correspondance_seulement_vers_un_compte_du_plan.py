from tresora import banques
import tresora.app as appli


def test_correspondance_seulement_vers_un_compte_du_plan(plan, client):
    etat = banques.charger(appli.BANQUES)
    etat["comptes"]["u1"] = {"nom": "CC", "fin": "1234", "banque": "B", "jusqua": "", "plan": "", "solde": None, "depuis": ""}
    banques.enregistrer(appli.BANQUES, etat)
    client.post("/banques/comptes", data={"csrf": client.jeton, "plan_u1": "Compte pirate"})
    assert banques.charger(appli.BANQUES)["comptes"]["u1"]["plan"] == ""
    client.post("/banques/comptes", data={"csrf": client.jeton, "plan_u1": "Livret A"})
    assert banques.charger(appli.BANQUES)["comptes"]["u1"]["plan"] == "Livret A"
