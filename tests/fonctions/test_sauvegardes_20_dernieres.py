from datetime import date

from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_sauvegardes_20_dernieres(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx")
    for i in range(23):
        c = Classeur(p)
        classeur.ajouter(c, {"date": date(2026, 1, 1), "compte": "Compte courant", "libelle": f"n{i}", "categorie": "", "montant": -1.0,
                   "remarque": "", "maman": False})
        classeur.enregistrer(c, tmp_path / "sauv")
    assert len(list((tmp_path / "sauv").glob("p *.xlsx"))) == 20
    assert len(classeur.operations(Classeur(p))) == 4 + 23
