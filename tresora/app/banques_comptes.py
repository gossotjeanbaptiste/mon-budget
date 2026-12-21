from tresora import banques
import tresora.app as appli


@appli.app.post("/banques/comptes")
def banques_comptes():
    def faire():
        etat = banques.charger(appli.BANQUES)
        appli.lire_correspondance(etat)
        banques.enregistrer(appli.BANQUES, etat)
        return "Correspondance des comptes enregistrée."
    return appli.action_banque(faire)
