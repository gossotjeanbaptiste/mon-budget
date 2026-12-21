from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_resume_du_plan_factice(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx"))
    r = classeur.resume(c)
    assert classeur.annee(c) == 2026 and not classeur.prevu_calcule(c) and c.col_prevu == "Dans le plan ?"
    assert (r["total"], r["moi"], r["banque"]) == (1773.51, 1763.51, 650.0)
    assert r["maman"] == round(r["total"] - 30 - r["moi"], 2)
    assert r["mois"][0] == {"nom": "Janvier", "entree": 1200.0, "sortie": 45.5}
    assert r["categories"] == [("Courses", 45.5), ("Abonnements", 10.99)]  # l'argent du proche n'est pas dedans
    assert classeur.categories(c) == ["Courses", "Abonnements", "Salaire", "Jeux et loisirs"]
    proche = next(o for o in classeur.operations(c) if o["libelle"] == "Courses pour un proche")
    assert proche["maman"] and not proche["virement"]
