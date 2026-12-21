from datetime import date
import openpyxl
import pytest

from tresora import classeur
from tresora.classeur import Classeur
from aides import DANGEREUX


@pytest.mark.parametrize("libelle", DANGEREUX)
def test_libelle_jamais_ecrit_en_formule(plan, tmp_path, libelle):
    c = Classeur(plan)
    r = classeur.ajouter(c, {"date": date(2026, 3, 1), "compte": "Compte courant", "libelle": libelle, "categorie": libelle,
                   "montant": -1.0, "remarque": libelle, "maman": False})
    classeur.enregistrer(c, tmp_path / "sauv")
    ws = openpyxl.load_workbook(plan)["Opérations"]
    for col in (3, 4, 8):  # Libellé, Catégorie, Remarque (D, E, I)
        cellule = ws.cell(r, col + 1)
        assert cellule.data_type == "s" and cellule.value == libelle
    assert ws.cell(r, 2).data_type == "f"  # la vraie formule du tableau (Mois), elle, reste une formule
    # la ligne suivante ne recopie pas un libellé dangereux comme formule
    c = Classeur(plan)
    r2 = classeur.ajouter(c, {"date": date(2026, 3, 2), "compte": "Compte courant", "libelle": "Normal", "categorie": "",
                    "montant": -1.0, "remarque": "", "maman": False})
    classeur.enregistrer(c, tmp_path / "sauv")
    ws = openpyxl.load_workbook(plan)["Opérations"]
    assert all(ws.cell(r2, k).data_type != "f" for k in range(3, 12))
