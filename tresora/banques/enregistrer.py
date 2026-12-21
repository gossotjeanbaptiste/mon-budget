from pathlib import Path
import json
import os
import tempfile


def enregistrer(dossier, etat):
    dossier = Path(dossier)
    dossier.mkdir(exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dossier, suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(etat, f, ensure_ascii=False, indent=1)
    os.replace(tmp, dossier / "etat.json")  # jamais d'état à moitié écrit
