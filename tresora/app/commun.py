from flask import session

import tresora.app as appli


@appli.app.context_processor
def commun():
    f = appli.fichier_actuel()
    return {"csrf": session.get("csrf"), "nom_fichier": f.name if f else "Aucun plan choisi", "eur": appli.eur, "proche": appli.nom_proche()}
