import tresora.app as appli


@appli.app.post("/banques/comptes")
def banques_comptes():
    return appli.action_banque(appli._banques_comptes)
