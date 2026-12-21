import pytest

from tresora.classeur import ErreurClasseur
from tresora.classeur import lire_operation


def test_formulaire():
    bon = {"date": "2027-03-02", "libelle": " Steam ", "montant": "19,99", "compte": "Compte courant", "sens": "depense"}
    assert lire_operation(bon, 2027, False)["montant"] == -19.99
    for mauvais in ({"date": "2026-03-02"}, {"montant": "abc"}, {"montant": "-3"}, {"libelle": ""}, {"compte": "Autre"}):
        with pytest.raises(ErreurClasseur):
            lire_operation(bon | mauvais, 2027, False)
