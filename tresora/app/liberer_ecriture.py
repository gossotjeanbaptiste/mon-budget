from flask import g

import tresora.app as appli


@appli.app.teardown_request
def liberer_ecriture(_erreur):
    if g.pop("verrou", False):
        appli.VERROU_ECRITURE.release()
