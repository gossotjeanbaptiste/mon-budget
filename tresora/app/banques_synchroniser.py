import tresora.app as appli


@appli.app.post("/banques/synchroniser")
def banques_synchroniser():
    return appli.action_banque(appli._banques_synchroniser)
