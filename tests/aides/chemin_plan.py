from pathlib import Path
import os

import tresora.app as appli


def chemin_plan(annee):
    """Le plan de l'année, à côté de l'appli ou dans le dossier parent (sauf variable BUDGET_TEST_AAAA)."""
    nom = f"Plan Financier Janvier decembre {annee}.xlsx"
    if f := os.environ.get(f"BUDGET_TEST_{annee}"):
        return Path(f)
    return next((d / nom for d in (appli.DONNEES, appli.DONNEES.parent) if (d / nom).is_file()), appli.DONNEES / nom)
