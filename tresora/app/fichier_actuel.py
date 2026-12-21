from pathlib import Path

import tresora.app as appli


def fichier_actuel():
    if f := appli.lire_config().get("fichier"):
        if Path(f).is_file():  # un chemin venu d'un autre PC (E:\...) ne doit pas masquer le plan trouvé ici
            return Path(f)
    return appli.par_defaut()
