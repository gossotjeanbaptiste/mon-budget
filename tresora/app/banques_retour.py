from flask import request

import tresora.app as appli


@appli.app.get("/banques/retour")
def banques_retour():
    return appli.finir_liaison(request.args)
