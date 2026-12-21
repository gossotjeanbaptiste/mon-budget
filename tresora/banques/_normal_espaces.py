import unicodedata


def _normal_espaces(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
