from datetime import date
import openpyxl

from tresora import banques
from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli
from aides import DANGEREUX


def test_libelle_de_banque_dangereux_valide(plan, client):
    etat = banques.charger(appli.BANQUES)
    banques.trier([banques._candidat("x1", date(2026, 3, 1), DANGEREUX[0], -5.0, "Compte courant", "banque")],
                  etat, classeur.operations(Classeur(plan)), 2026)
    banques.enregistrer(appli.BANQUES, etat)
    client.post("/banques/valider", data={"csrf": client.jeton, "action": "ajouter", "choix": "x1", "categorie_x1": ""})
    ws = openpyxl.load_workbook(plan)["Opérations"]
    cellules = [c for c in ws["D"] if c.value == DANGEREUX[0]]
    assert cellules and all(c.data_type == "s" for c in cellules)
