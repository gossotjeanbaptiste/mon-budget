from datetime import datetime
from pathlib import Path
import os
import shutil
import tempfile

from tresora import classeur


def enregistrer(cl, dossier_sauvegardes, garder=20):
    """Sauvegarde l'ancienne version, puis remplace le fichier d'un coup (jamais à moitié écrit)."""
    classeur._suivre_soldes(cl)
    classeur._validations(cl)
    cl.wb.calculation.fullCalcOnLoad = True  # Excel recalcule tout à l'ouverture
    dossier = Path(dossier_sauvegardes)
    dossier.mkdir(parents=True, exist_ok=True)
    horo = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
    shutil.copy2(cl.chemin, dossier / f"{cl.chemin.stem} {horo}.xlsx")
    for vieux in sorted(dossier.glob(f"{cl.chemin.stem} *.xlsx"))[:-garder]:
        vieux.unlink()
    fd, tmp = tempfile.mkstemp(suffix=".xlsx", dir=cl.chemin.parent)
    os.close(fd)
    try:
        cl.wb.save(tmp)
        os.replace(tmp, cl.chemin)
    except PermissionError as e:
        raise classeur.ErreurClasseur("Le fichier est ouvert dans Excel : ferme-le, puis réessaie.") from e
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
