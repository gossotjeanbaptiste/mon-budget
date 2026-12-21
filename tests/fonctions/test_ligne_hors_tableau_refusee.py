import pytest

from tresora import classeur
from tresora.classeur import Classeur
from tresora.classeur import ErreurClasseur
from aides import plan_essai


def test_ligne_hors_tableau_refusee(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx"))
    for r in (1, 999):
        with pytest.raises(ErreurClasseur, match="n'existe plus"):
            classeur.supprimer(c, r)
        with pytest.raises(ErreurClasseur):
            classeur.modifier(c, r, {})
