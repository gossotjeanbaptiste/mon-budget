from tresora import banques
import tresora.app as appli


@appli.app.post("/banques/oublier/<uid>")
def banques_oublier(uid):
    def faire():
        etat = banques.charger(appli.BANQUES)
        cpt = etat["comptes"].pop(uid, None)
        banques.enregistrer(appli.BANQUES, etat)
        return f"{cpt['nom']} n'est plus relié à Trésora." if cpt else None
    return appli.action_banque(faire)
