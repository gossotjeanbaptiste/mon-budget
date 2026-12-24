from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_sauvegardes_d_un_plan_au_nom_proche(tmp_path):
    dossier = tmp_path / "s"
    for nom, fois in (("Budget 2025", 2), ("Budget [1]", 1), ("Budget", 4)):
        chemin = plan_essai(tmp_path / f"{nom}.xlsx")
        for _ in range(fois):
            classeur.enregistrer(Classeur(chemin), dossier, garder=3)
    assert [len(classeur.sauvegardes(dossier, nom)) for nom in ("Budget 2025", "Budget [1]", "Budget")] == [2, 1, 3]
