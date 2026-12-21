from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_vider_la_derniere_ligne_en_2026(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx", ops=[(1, 1, "Livret A", "Seule", "", 1.0, "")])
    c = Classeur(p)
    r = classeur.operations(c)[0]["ligne"]
    classeur.supprimer(c, r)
    assert c.ws.cell(r, c.col["Dans le plan ?"]).value is None and classeur.operations(c) == []
