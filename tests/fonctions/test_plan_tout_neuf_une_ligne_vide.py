from datetime import date

from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_plan_tout_neuf_une_ligne_vide(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx", ops=[]))
    assert classeur.operations(c) == []
    r1 = classeur.bornes(c)[1]
    assert classeur.ajouter(c, {"date": date(2026, 1, 3), "compte": "Livret A", "libelle": "Intérêts", "categorie": "", "montant": 2.0,
                      "remarque": "", "maman": False}) == r1  # la ligne vide est remplie, pas une ligne de plus
    classeur.enregistrer(c, tmp_path / "s")
    assert [o["libelle"] for o in classeur.operations(Classeur(c.chemin))] == ["Intérêts"]
