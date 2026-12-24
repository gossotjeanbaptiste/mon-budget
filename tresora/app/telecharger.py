from flask import abort
from flask import send_file

import tresora.app as appli


@appli.app.get("/fichier/telecharger")
def telecharger():
    f = appli.fichier_actuel()
    if not f or not f.is_file():
        abort(404)
    return send_file(f, as_attachment=True, download_name=f.name)
