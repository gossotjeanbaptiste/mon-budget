from cryptography.hazmat.primitives import serialization
from pathlib import Path

from tresora import banques


def ouvrir_cle(dossier, mot_de_passe):
    """Déchiffre la clé du disque ; le résultat ne vit qu'en mémoire."""
    f = Path(dossier) / "cle.pem"
    cle = banques._charger_cle(f.read_bytes(), mot_de_passe) if f.is_file() and mot_de_passe else None
    if cle is None:
        raise banques.ErreurBanque("Mot de passe de la clé incorrect.")
    return cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()
