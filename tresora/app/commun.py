from flask import session

import tresora.app as appli


@appli.app.context_processor
def commun():
    return {"csrf": session.get("csrf"), "nom_fichier": appli.fichier_actuel().name, "eur": appli.eur, "proche": appli.nom_proche()}
