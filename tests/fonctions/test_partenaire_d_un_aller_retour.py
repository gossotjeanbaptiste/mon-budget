from datetime import date

from tresora import classeur
from tresora.classeur import Classeur
from aides import plan_essai


def test_partenaire_d_un_aller_retour(tmp_path):
    """Trois virements du même montant le même jour : chaque ligne retrouve la sienne, pas la voisine."""
    c = Classeur(plan_essai(tmp_path / "p.xlsx", ops=[]))
    for de, vers in (("Compte courant", "Livret jeune"), ("Livret jeune", "Compte courant"), ("Livret A", "Compte courant")):
        classeur.ajouter_virement(c, {"date": date(2026, 3, 3), "de": de, "vers": vers, "montant": 50.0, "remarque": ""})
    lignes = [o["ligne"] for o in classeur.operations(c) if o["virement"]]
    for a, b in zip(lignes[::2], lignes[1::2]):
        assert classeur.partenaire(c, a) == b and classeur.partenaire(c, b) == a
