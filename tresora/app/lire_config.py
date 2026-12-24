import json

from flask import abort

import tresora.app as appli


def lire_config():
    try:
        with appli.VERROU_CONFIG:
            return json.loads(appli.CONFIG.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}  # premier lancement
    except (OSError, ValueError):
        # surtout pas {} : Trésora croirait à un premier lancement et laisserait choisir un nouveau mot de passe
        abort(500, f"Le fichier de réglages est illisible : {appli.CONFIG}. Restaure-le, ou supprime-le pour repartir de zéro.")
