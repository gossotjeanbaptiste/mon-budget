from tresora import banques


def test_cle_stable():
    assert banques._cle("a", 1) == banques._cle("a", 1) != banques._cle("a", 2) and len(banques._cle("x")) == 20
