from tresora import banques
import tresora.app as appli


def _banques_comptes():
    etat = banques.charger(appli.BANQUES)
    appli.lire_correspondance(etat)
    banques.enregistrer(appli.BANQUES, etat)
    return "Correspondance des comptes enregistrée."
