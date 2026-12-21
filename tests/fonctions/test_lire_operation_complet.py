import pytest

from tresora.classeur import ErreurClasseur
from tresora.classeur import lire_operation


def test_lire_operation_complet():
    bon = {"date": "2026-05-02", "libelle": "Prime", "montant": "100 €", "compte": "Livret A", "sens": "rentree",
           "categorie": " Salaire ", "maman": "on", "prevu": "Probable", "remarque": "r"}
    op = lire_operation(bon, 2026, True)
    assert (op["montant"], op["categorie"], op["maman"], op["prevu_saisi"]) == (100.0, "Salaire", True, "Probable")
    assert lire_operation(bon | {"prevu": "Peut-être"}, 2026, True)["prevu_saisi"] == "Non"
    assert "prevu_saisi" not in lire_operation(bon, 2026, False)
    for mauvais in ({"libelle": "x" * 121}, {"montant": "nan"}, {"montant": "inf"}, {"date": ""}):
        with pytest.raises(ErreurClasseur):
            lire_operation(bon | mauvais, 2026, False)
