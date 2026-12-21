from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from tresora import banques


def chiffrer_cle(contenu, mot_de_passe):
    """Vérifie une clé privée RSA envoyée et la renvoie chiffrée par le mot de passe (PEM)."""
    if len(mot_de_passe) < 8:
        raise banques.ErreurBanque("Choisis un mot de passe d'au moins 8 caractères pour protéger la clé.")
    if b"PRIVATE KEY-----" not in contenu[:200]:
        raise banques.ErreurBanque("Ce fichier n'est pas une clé privée (il doit commencer par -----BEGIN … PRIVATE KEY-----).")
    cle = banques._charger_cle(contenu, "") or banques._charger_cle(contenu, mot_de_passe)  # en clair, ou déjà chiffrée avec ce mot de passe
    if not isinstance(cle, rsa.RSAPrivateKey):
        raise banques.ErreurBanque("Cette clé privée est illisible : RSA attendue, en clair ou chiffrée avec ce mot de passe.")
    return cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                             serialization.BestAvailableEncryption(mot_de_passe.encode()))
