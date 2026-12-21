import pytest

from tresora import banques


def test_releve_trop_gros():
    with pytest.raises(banques.ErreurBanque, match="trop gros"):
        banques.lire_releve("r.csv", b"0" * (5 * 1024 * 1024 + 1), "Compte courant")
