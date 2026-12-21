import re


def _champ_ofx(bloc, nom):
    """Valeur de la balise <nom> dans un bloc OFX (les balises OFX ne se ferment pas toujours) ; "" si absente."""
    return (re.search(rf"<{nom}>([^<\r\n]*)", bloc, re.I) or [None, ""])[1].strip()
