import pytest

from tresora import classeur
from tresora.classeur import Classeur, ErreurClasseur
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
    for case in ("E5", "E7"):  # jamais calculées par Excel : le dire, plutôt que lire 0
        with pytest.raises(ErreurClasseur, match=f"La case {case} de « Synthèse »"):
            classeur.valeur(c, "Synthèse", case)
    c.cache["Synthèse"]["E5"] = 12.5  # calculée par Excel
    assert classeur.valeur(c, "Synthèse", "E5") == 12.5 and classeur.valeur(c, "Synthèse", "E6") == 100.0
