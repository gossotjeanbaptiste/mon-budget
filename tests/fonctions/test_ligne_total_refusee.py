import openpyxl
import pytest

from tresora.classeur import Classeur, ErreurClasseur
from aides import plan_essai


def test_ligne_total_refusee(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx")
    wb = openpyxl.load_workbook(p)
    wb["Opérations"].tables["TabOperations"].totalsRowCount = 1
    wb.save(p)
    with pytest.raises(ErreurClasseur, match="Ligne Total"):
        Classeur(p)
