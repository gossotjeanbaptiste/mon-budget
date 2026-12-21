from tresora import banques
import tresora.app as appli


def _banques_liste():
    etat = banques.charger(appli.BANQUES)
    etat["liste"] = banques.liste_banques(etat["app_id"], appli.CLE["pem"])
    banques.enregistrer(appli.BANQUES, etat)
    return f"{len(etat['liste'])} banques trouvées."
