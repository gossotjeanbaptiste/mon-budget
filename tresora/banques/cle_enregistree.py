from pathlib import Path


def cle_enregistree(dossier):
    return (Path(dossier) / "cle.pem").is_file()
