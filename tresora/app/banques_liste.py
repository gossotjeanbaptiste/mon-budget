import tresora.app as appli


@appli.app.post("/banques/liste")
def banques_liste():
    return appli.action_banque(appli._banques_liste)
