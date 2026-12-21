import pytest

from tresora.classeur import Classeur
from tresora.classeur import ErreurClasseur


def test_classeur_refuse_les_mauvais_fichiers(tmp_path):
    with pytest.raises(ErreurClasseur, match="introuvable"):
        Classeur(tmp_path / "absent.xlsx")
    (tmp_path / "faux.xlsx").write_bytes(b"pas un zip")
    with pytest.raises(ErreurClasseur, match="lisible"):
        Classeur(tmp_path / "faux.xlsx")
    import openpyxl
    openpyxl.Workbook().save(tmp_path / "vide.xlsx")
    with pytest.raises(ErreurClasseur, match="tableau d'opérations"):
        Classeur(tmp_path / "vide.xlsx")
