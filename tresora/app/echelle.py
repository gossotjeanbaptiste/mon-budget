import math


def echelle(bas, haut):
    """Graduations « rondes » (1, 2, 2,5, 5 × 10ⁿ), au plus 5 intervalles, englobant [bas, haut]."""
    ordre = 10 ** math.floor(math.log10((haut - bas) / 5))
    pas = next(k * ordre for k in (1, 2, 2.5, 5, 10) if (haut - bas) / (k * ordre) <= 5)
    return pas, pas * math.floor(bas / pas), pas * math.ceil(haut / pas)
