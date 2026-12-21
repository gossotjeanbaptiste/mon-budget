from tresora import banques


class PeriodeRefusee(banques.ErreurBanque):
    """La banque refuse de remonter aussi loin dans le passé."""
