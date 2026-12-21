from cryptography.hazmat.primitives import serialization
import pytest

from tresora import banques


def test_cle_non_rsa_refusee():
    from cryptography.hazmat.primitives.asymmetric import ec
    cle = ec.generate_private_key(ec.SECP256R1())
    pem = cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    with pytest.raises(banques.ErreurBanque, match="RSA"):
        banques.chiffrer_cle(pem, "motdepasse")
