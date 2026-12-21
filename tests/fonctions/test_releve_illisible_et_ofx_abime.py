import pytest

from tresora import banques


def test_releve_illisible_et_ofx_abime():
    with pytest.raises(banques.ErreurBanque, match="texte lisible"):
        banques._texte(b"\x81\x8d\x8f\x90\x9d\xff\xfe")
    ops = banques.lire_ofx(b"<OFX><STMTTRN><DTPOSTED>abc<TRNAMT>x</STMTTRN><STMTTRN><DTPOSTED>20260101<TRNAMT>2</STMTTRN>",
                           "Livret A")
    assert [o["montant"] for o in ops] == [2.0]
