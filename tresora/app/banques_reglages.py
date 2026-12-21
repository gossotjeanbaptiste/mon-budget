import tresora.app as appli


@appli.app.post("/banques/reglages")
def banques_reglages():
    return appli.action_banque(appli._banques_reglages)
