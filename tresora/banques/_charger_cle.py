from cryptography.hazmat.primitives import serialization


def _charger_cle(pem, mot_de_passe):
    try:
        return serialization.load_pem_private_key(pem, password=mot_de_passe.encode() or None)
    except (ValueError, TypeError):
        return None
