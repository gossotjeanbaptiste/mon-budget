import tresora.app as appli


@appli.app.post("/banques/valider")
def banques_valider():
    return appli.action_banque(appli._banques_valider)
