from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_valeur_formule_inconnue_lit_le_cache(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx")
    import openpyxl
    wb = openpyxl.load_workbook(p)
    wb["Synthèse"]["E5"] = "=SUM(A1:A3)"
    wb["Synthèse"]["E6"] = "=Synthèse!E18"
    wb["Synthèse"]["E7"] = "=1/0"
    wb.save(p)
    c = Classeur(p)
    assert classeur.valeur(c, "Synthèse", "E5") == 0.0  # jamais calculée par Excel : pas de valeur en cache
    assert classeur.valeur(c, "Synthèse", "E6") == 100.0 and classeur.valeur(c, "Synthèse", "E7") == 0.0
