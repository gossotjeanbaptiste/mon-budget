from flask import request

from tresora import banques
import tresora.app as appli


def _banques_deverrouiller():
    appli.CLE["pem"] = banques.ouvrir_cle(appli.BANQUES, request.form.get("mot_de_passe", ""))
    return "Clé déverrouillée jusqu'à l'arrêt de Trésora."
