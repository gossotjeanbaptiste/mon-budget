from datetime import date

from tresora import banques
import tresora.app as appli
from aides import texte


def test_valider_plan_ouvert_dans_excel_rien_perdu(plan, client, monkeypatch):
    etat = banques.charger(appli.BANQUES)
    etat["a_valider"].append(banques._candidat("e1", date(2026, 3, 1), "X", -5.0, "Compte courant", "banque") | {"categorie": ""})
    banques.enregistrer(appli.BANQUES, etat)

    def refus(*a):
        raise PermissionError
    with monkeypatch.context() as m:
        m.setattr("os.replace", refus)
        rep = client.post("/banques/valider", data={"csrf": client.jeton, "action": "ajouter", "choix": "e1"}, follow_redirects=True)
    assert "ouvert dans Excel" in texte(rep)
    assert [a["cle"] for a in banques.charger(appli.BANQUES)["a_valider"]] == ["e1"]  # toujours à valider
