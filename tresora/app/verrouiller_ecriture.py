from flask import g
from flask import request

import tresora.app as appli


@appli.app.before_request
def verrouiller_ecriture():
    # Après la connexion et le jeton CSRF : seules les requêtes acceptées attendent leur tour.
    if request.method == "POST":
        appli.VERROU_ECRITURE.acquire()
        g.verrou = True
