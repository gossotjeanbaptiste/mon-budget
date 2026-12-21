from tresora import banques
import tresora.app as appli
from aides import texte


def test_deverrouiller_la_cle(plan, client):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    pem = rsa.generate_private_key(public_exponent=65537, key_size=2048).private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    appli.BANQUES.mkdir()
    (appli.BANQUES / "cle.pem").write_bytes(banques.chiffrer_cle(pem, "motdepasse"))
    rep = client.post("/banques/deverrouiller", data={"csrf": client.jeton, "mot_de_passe": "motdepasse"}, follow_redirects=True)
    assert "Clé déverrouillée" in texte(rep) and appli.CLE["pem"].startswith("-----BEGIN PRIVATE KEY")
