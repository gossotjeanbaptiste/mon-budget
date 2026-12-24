from flask import request
import urllib.parse

import tresora.app as appli


@appli.app.post("/banques/coller")
def banques_coller():
    adresse = (request.form.get("adresse") or "").strip()
    return appli.action_banque(appli._finir_liaison, dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(adresse).query)))
