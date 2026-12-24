from glob import escape
from pathlib import Path


def sauvegardes(dossier, nom):
    """Sauvegardes datées du plan nom (sans .xlsx), de la plus ancienne à la plus récente ; jamais celles d'un plan au nom proche."""
    return sorted(Path(dossier).glob(f"{escape(nom)} [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]_*.xlsx"))
