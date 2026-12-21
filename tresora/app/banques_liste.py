from tresora import banques
import tresora.app as appli


@appli.app.post("/banques/liste")
def banques_liste():
    def faire():
        etat = banques.charger(appli.BANQUES)
        etat["liste"] = banques.liste_banques(etat["app_id"], appli.CLE["pem"])
        banques.enregistrer(appli.BANQUES, etat)
        return f"{len(etat['liste'])} banques trouvées."
    return appli.action_banque(faire)
