import tresora.app as appli


@appli.app.post("/banques/releve")
def banques_releve():
    return appli.action_banque(appli._banques_releve)
