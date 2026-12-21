import json

import tresora.app as appli


def lire_config():
    try:
        return json.loads(appli.CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
