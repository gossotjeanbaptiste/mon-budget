import tresora.app as appli


@appli.app.post("/banques/deverrouiller")
def banques_deverrouiller():
    return appli.action_banque(appli._banques_deverrouiller)
