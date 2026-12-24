import openpyxl

from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_liste_des_categories_sans_limite(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx")
    wb = openpyxl.load_workbook(p)
    for i, nom in enumerate([f"Catégorie {k}" for k in range(25)] + ["Sans catégorie", "Total"], start=2):
        wb["Par catégorie"].cell(i, 1, nom)
    wb.save(p)
    classeur.enregistrer(Classeur(p), tmp_path / "s")
    listes = openpyxl.load_workbook(p)["Opérations"].data_validations.dataValidation
    assert "'Par catégorie'!$A$2:$A$26" in [d.formula1 for d in listes]
