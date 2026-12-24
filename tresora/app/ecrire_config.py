import json
import os

import tresora.app as appli


def ecrire_config(**k):
    with appli.VERROU_CONFIG:
        tmp = appli.CONFIG.with_suffix(".tmp")
        tmp.write_text(json.dumps(appli.lire_config() | k, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, appli.CONFIG)  # jamais de réglages à moitié écrits
