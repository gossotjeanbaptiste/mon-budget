from datetime import date

from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_partenaire_de_virement(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx"))
    classeur.ajouter_virement(c, {"date": date(2026, 3, 3), "de": "Compte courant", "vers": "Livret A", "montant": 10.0, "remarque": ""})
    legs = [o for o in classeur.operations(c) if o["virement"]]
    assert classeur.partenaire(c, legs[0]["ligne"]) == legs[1]["ligne"] and classeur.partenaire(c, legs[1]["ligne"]) == legs[0]["ligne"]
    assert classeur.partenaire(c, classeur.operations(c)[0]["ligne"]) is None
