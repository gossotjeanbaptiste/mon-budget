from datetime import date

import tresora.app as appli


def par_defaut():
    """Le plan de l'année en cours, à côté de l'appli puis dans le dossier parent (le premier qui existe)."""
    nom = f"Plan Financier Janvier decembre {date.today().year}.xlsx"
    return next((d / nom for d in (appli.DONNEES, appli.DONNEES.parent) if (d / nom).is_file()), appli.DONNEES / nom)
