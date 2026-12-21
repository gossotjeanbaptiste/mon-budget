import tresora.app as appli


@appli.app.post("/banques/oublier/<uid>")
def banques_oublier(uid):
    return appli.action_banque(appli._banques_oublier, uid)
