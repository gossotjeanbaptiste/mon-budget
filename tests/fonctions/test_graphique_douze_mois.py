from tresora import classeur
from tresora.classeur import Classeur
from tresora.classeur import MOIS
import tresora.app as appli
from aides import plan_essai


def test_graphique_douze_mois(tmp_path):
    r = classeur.resume(Classeur(plan_essai(tmp_path / "p.xlsx")))
    g = appli.graphique(r["mois"])
    assert len(g["zones"]) == 12 and len(g["barres"]) == 3  # janvier : entrée et sortie ; février : sortie
    assert appli.graphique([{"nom": m, "entree": 0.0, "sortie": 0.0} for m in MOIS])["barres"] == []
