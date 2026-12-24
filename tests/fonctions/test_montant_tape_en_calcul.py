import openpyxl

from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_montant_tape_en_calcul(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx")
    wb = openpyxl.load_workbook(p)
    wb["Opérations"]["G3"] = "=15+20"
    wb.save(p)
    assert classeur.operations(Classeur(p))[1]["montant"] == -35.0
