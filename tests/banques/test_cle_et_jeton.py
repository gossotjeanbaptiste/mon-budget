from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import jwt
import pytest

from tresora import banques


def test_cle_et_jeton(tmp_path):
    cle = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    with pytest.raises(banques.ErreurBanque, match="8 caractères"):
        banques.chiffrer_cle(pem, "court")
    with pytest.raises(banques.ErreurBanque):
        banques.chiffrer_cle(b"pas une cle", "motdepasse")
    (tmp_path / "cle.pem").write_bytes(banques.chiffrer_cle(pem, "motdepasse"))
    assert b"ENCRYPTED" in (tmp_path / "cle.pem").read_bytes() and pem not in (tmp_path / "cle.pem").read_bytes()
    with pytest.raises(banques.ErreurBanque, match="incorrect"):
        banques.ouvrir_cle(tmp_path, "mauvais")
    texte = banques.ouvrir_cle(tmp_path, "motdepasse")
    j = banques.jeton("app-123", texte)
    assert jwt.get_unverified_header(j)["kid"] == "app-123"
    claims = jwt.decode(j, cle.public_key(), algorithms=["RS256"], audience="api.enablebanking.com")
    assert claims["iss"] == "enablebanking.com" and claims["exp"] - claims["iat"] <= 86400
    # une clé déjà chiffrée avec le même mot de passe est acceptée telle quelle
    assert banques.chiffrer_cle((tmp_path / "cle.pem").read_bytes(), "motdepasse")
    banques.enregistrer(tmp_path, {"app_id": "x"})
    assert banques.charger(tmp_path)["app_id"] == "x" and banques.charger(tmp_path)["a_valider"] == []
