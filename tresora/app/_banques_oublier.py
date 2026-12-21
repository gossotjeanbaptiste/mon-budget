from tresora import banques
import tresora.app as appli


def _banques_oublier(uid):
    etat = banques.charger(appli.BANQUES)
    cpt = etat["comptes"].pop(uid, None)
    banques.enregistrer(appli.BANQUES, etat)
    return f"{cpt['nom']} n'est plus relié à Trésora." if cpt else None
