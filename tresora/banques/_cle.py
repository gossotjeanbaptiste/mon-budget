import hashlib


def _cle(*morceaux):
    return hashlib.sha256("|".join(map(str, morceaux)).encode()).hexdigest()[:20]  # reconnaît une opération déjà vue
