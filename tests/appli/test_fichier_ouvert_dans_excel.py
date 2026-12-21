import pytest

from tresora import classeur
from tresora.classeur import Classeur
from tresora.classeur import ErreurClasseur
from aides import op


def test_fichier_ouvert_dans_excel(f27, tmp_path, monkeypatch):
    c = Classeur(f27)
    classeur.ajouter(c, op())

    def refus(*a):
        raise PermissionError

    monkeypatch.setattr("os.replace", refus)
    with pytest.raises(ErreurClasseur, match="ouvert dans Excel"):
        classeur.enregistrer(c, tmp_path)
    assert not list(f27.parent.glob("tmp*.xlsx"))  # pas de fichier temporaire oublié
