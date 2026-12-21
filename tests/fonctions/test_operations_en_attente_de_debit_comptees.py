from datetime import date

from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_operations_en_attente_de_debit_comptees(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx"))
    r0 = classeur.resume(c)
    l = classeur.ajouter(c, {"date": date(2026, 6, 1), "compte": "Compte courant", "libelle": "Hôtel", "categorie": "", "montant": -80.0,
                   "remarque": "En attente de débit", "maman": False})
    classeur.enregistrer(c, tmp_path / "s")
    r = classeur.resume(Classeur(c.chemin))
    # le solde en banque (Synthèse) ne compte pas encore ce débit : 650 € affichés = 570 € une fois débité
    assert r["banque"] == round(r0["banque"] - 80.0, 2) and r["total"] == round(r0["total"] - 80.0, 2) and l > 0
