from flask import session

import tresora.app as appli


@appli.app.before_request
def verrouiller_inactif():
    """15 minutes sans rien faire : Trésora se verrouille (mot de passe redemandé, clé bancaire oubliée)."""
    if not session.get("connecte"):
        return
    maintenant = appli.maintenant()
    if maintenant - session.get("vu", 0) > appli.INACTIVITE:
        session.clear()
        session["verrouille"] = True  # dit pourquoi sur la page de connexion
        appli.CLE["pem"] = ""
        return  # exiger_connexion renvoie vers la connexion ; une écriture en cours n'a pas lieu
    session["vu"] = maintenant
    if appli.CLE["pem"]:
        appli._programmer_oubli()
