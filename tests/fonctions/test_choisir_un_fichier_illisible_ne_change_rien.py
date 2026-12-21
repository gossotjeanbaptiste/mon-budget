import pytest

from tresora.classeur import ErreurClasseur
import tresora.app as appli


def test_choisir_un_fichier_illisible_ne_change_rien(plan, tmp_path):
    (tmp_path / "abime.xlsx").write_bytes(b"x")
    with pytest.raises(ErreurClasseur):
        appli.choisir_fichier(tmp_path / "abime.xlsx")
    assert appli.fichier_actuel() == plan
