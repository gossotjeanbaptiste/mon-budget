import pytest

from tresora import banques


def test_sans_cle_pas_d_appel():
    with pytest.raises(banques.ErreurBanque, match="déverrouille"):
        banques.appel("GET", "/aspsps", "app", "")
