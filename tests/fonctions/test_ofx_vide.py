import pytest

from tresora import banques


def test_ofx_vide():
    with pytest.raises(banques.ErreurBanque, match="Aucune opération"):
        banques.lire_releve("r.ofx", b"<OFX></OFX>", "Compte courant")
    assert banques.lire_releve("r.txt", b"<OFX><STMTTRN><DTPOSTED>20260101<TRNAMT>-1<NAME>A</STMTTRN></OFX>", "Livret A")
