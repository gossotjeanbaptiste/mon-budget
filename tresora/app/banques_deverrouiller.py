from flask import request

from tresora import banques
import tresora.app as appli


@appli.app.post("/banques/deverrouiller")
def banques_deverrouiller():
    def faire():
        appli.CLE["pem"] = banques.ouvrir_cle(appli.BANQUES, request.form.get("mot_de_passe", ""))
        return "Clé déverrouillée jusqu'à l'arrêt de Trésora."
    return appli.action_banque(faire)
