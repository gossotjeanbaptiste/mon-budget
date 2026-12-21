import re
import unicodedata

from tresora import banques


def _mot_cle(libelle):
    for mot in re.split(r"[^\w]+", unicodedata.normalize("NFKD", libelle).encode("ascii", "ignore").decode().lower()):
        if len(mot) >= 3 and not mot.isdigit() and mot not in banques._BRUIT and not re.search(r"\d{2}", mot):
            return mot
    return ""
