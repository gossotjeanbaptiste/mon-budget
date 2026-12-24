from datetime import datetime
from pathlib import Path
import shutil

from tresora import classeur


def sauvegarder(chemin, dossier, garder=20):
    """Copie le plan dans dossier avant de le changer, et ne garde que ses dernières copies."""
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    horo = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
    shutil.copy2(chemin, dossier / f"{chemin.stem} {horo}.xlsx")
    for vieux in classeur.sauvegardes(dossier, chemin.stem)[:-garder]:
        vieux.unlink()
