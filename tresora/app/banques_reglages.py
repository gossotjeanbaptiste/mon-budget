from flask import request

from tresora import banques
import tresora.app as appli


@appli.app.post("/banques/reglages")
def banques_reglages():
    def faire():
        etat = banques.charger(appli.BANQUES)
        etat["app_id"] = (request.form.get("app_id") or "").strip()[:64]
        envoi = request.files.get("cle")
        if envoi and envoi.filename:
            mdp = request.form.get("mot_de_passe", "")
            chiffree = banques.chiffrer_cle(envoi.read(16 * 1024), mdp)
            appli.BANQUES.mkdir(exist_ok=True)
            (appli.BANQUES / "cle.pem").write_bytes(chiffree)
            appli.CLE["pem"] = banques.ouvrir_cle(appli.BANQUES, mdp)
        banques.enregistrer(appli.BANQUES, etat)
        return "Réglages Enable Banking enregistrés."
    return appli.action_banque(faire)
