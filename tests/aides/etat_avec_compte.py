from tresora import banques
import tresora.app as appli


def etat_avec_compte(**cpt):
    etat = banques.charger(appli.BANQUES)
    etat["app_id"] = "app"
    etat["comptes"]["u1"] = {"nom": "Compte chèques", "fin": "1234", "banque": "CIC", "jusqua": "", "plan": "Compte courant",
                             "solde": None, "depuis": ""} | cpt
    banques.enregistrer(appli.BANQUES, etat)
    return etat
