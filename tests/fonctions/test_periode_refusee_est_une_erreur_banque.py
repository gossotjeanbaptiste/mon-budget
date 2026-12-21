from tresora import banques


def test_periode_refusee_est_une_erreur_banque():
    assert issubclass(banques.PeriodeRefusee, banques.ErreurBanque)
