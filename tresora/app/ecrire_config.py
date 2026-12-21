import json

import tresora.app as appli


def ecrire_config(**k):
    appli.CONFIG.write_text(json.dumps(appli.lire_config() | k, ensure_ascii=False), encoding="utf-8")
