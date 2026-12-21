import pytest

from tresora.classeur import Classeur
from tresora.classeur import ErreurClasseur
from aides import plan_essai


def test_tableau_pas_en_colonne_a(tmp_path):
    import openpyxl
    p = plan_essai(tmp_path / "p.xlsx")
    wb = openpyxl.load_workbook(p)
    ws = wb["Opérations"]
    ws.tables["TabOperations"].ref = "B1:K5"
    wb.save(p)
    with pytest.raises(ErreurClasseur, match="colonne A"):
        Classeur(p)
