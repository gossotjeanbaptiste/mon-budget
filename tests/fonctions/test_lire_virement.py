from datetime import date
import pytest

from tresora.classeur import ErreurClasseur
from tresora.classeur import lire_virement
from aides import VIR


def test_lire_virement():
    assert lire_virement(VIR, 2026) == {"date": date(2026, 4, 1), "montant": 25.5, "de": "Compte courant", "vers": "Livret A",
                                       "remarque": "épargne"}
    for mauvais, message in (({"date": "x"}, "date"), ({"date": "2025-04-01"}, "2026"), ({"montant": "abc"}, "nombre"),
                             ({"montant": "0"}, "positif"), ({"montant": "2000000"}, "positif"), ({"de": "Autre"}, "liste"),
                             ({"vers": "Compte courant"}, "différents")):
        with pytest.raises(ErreurClasseur, match=message):
            lire_virement(VIR | mauvais, 2026)
    assert lire_virement(VIR | {"montant": "1\u202f234,50\u00a0€"}, 2026)["montant"] == 1234.5  # copié d'un site
    assert len(lire_virement(VIR | {"remarque": "x" * 500}, 2026)["remarque"]) == 200
