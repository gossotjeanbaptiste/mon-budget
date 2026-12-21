from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli
from aides import plan_essai


def test_fins_de_mois_et_variations(tmp_path):
    r = classeur.resume(Classeur(plan_essai(tmp_path / "p.xlsx")))
    fins = appli.fins_de_mois(r["evolution"], 2026)
    assert fins[0]["nom"] == "Janvier" and fins[0]["variation"] == round(1200 - 45.5, 2) and fins[1]["variation"] == -10.99
    v = appli.variations(fins)
    assert len(v["zones"]) == 12 and any(b["neg"] for b in v["barres"])
