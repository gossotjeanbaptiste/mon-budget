from datetime import date

from tresora import banques
from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli
from aides import texte


def test_valider_refuse_autre_annee_ou_compte(plan, client):
    etat = banques.charger(appli.BANQUES)
    etat["a_valider"] += [banques._candidat("y", date(2025, 3, 1), "Vieux", -1.0, "Compte courant", "banque") | {"categorie": ""},
                          banques._candidat("z", date(2026, 3, 1), "Ailleurs", -1.0, "Compte pirate", "banque") | {"categorie": ""}]
    banques.enregistrer(appli.BANQUES, etat)
    for cle in ("y", "z"):
        rep = client.post("/banques/valider", data={"csrf": client.jeton, "action": "ajouter", "choix": cle}, follow_redirects=True)
        assert "ne va pas dans ce plan" in texte(rep)
    assert len(banques.charger(appli.BANQUES)["a_valider"]) == 2  # rien de perdu
    assert len(classeur.operations(Classeur(plan))) == 4
