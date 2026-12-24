from datetime import date

import openpyxl

from tresora import banques
from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli
from aides import etat_avec_compte, plan_essai, texte


def test_synchro_note_le_solde_de_la_banque(tmp_path, client, monkeypatch):
    an = date.today().year
    plan = plan_essai(tmp_path / "plan.xlsx", annee=an)
    appli.choisir_fichier(plan)
    solde = lambda: openpyxl.load_workbook(plan)["Synthèse"]["E19"].value  # noqa: E731
    synchro = lambda: texte(client.post("/banques/synchroniser", data={"csrf": client.jeton}, follow_redirects=True))  # noqa: E731
    etat = etat_avec_compte()
    attente = {"cle": "p", "date": date.today().isoformat(), "libelle": "CARTE BIOT", "montant": -3.0, "compte": "Compte courant", "venait_attente": True}
    etat["a_valider"].append(attente)  # passée en débitée à la main : la banque ne l'a pas encore retirée
    banques.enregistrer(appli.BANQUES, etat)
    monkeypatch.setattr(banques, "transactions", lambda *a: [
        {"entry_reference": "a", "status": "BOOK", "booking_date": f"{an}-03-01", "transaction_amount": {"amount": "-12.5"},
         "remittance_information": ["CARTE LIDL"]}])
    monkeypatch.setattr(banques, "solde", lambda *a: 400.0)

    synchro()
    assert solde() == 412.5  # l'opération à valider n'est pas encore dans le plan
    cles = [a["cle"] for a in banques.charger(appli.BANQUES)["a_valider"]]
    assert len(cles) == 2
    client.post("/banques/valider", data={"csrf": client.jeton, "action": "ajouter", "choix": cles})
    assert solde() == 397.0  # les deux sont dans le plan
    sauvegardes = len(list(appli.SAUVEGARDES.iterdir()))
    synchro()
    assert solde() == 397.0 and len(list(appli.SAUVEGARDES.iterdir())) == sauvegardes  # rien à changer : le plan n'est pas réécrit

    monkeypatch.setattr(banques, "solde", lambda *a: None)  # la banque ne donne pas de solde
    synchro()
    assert solde() == 397.0

    def ouvert(*a):
        raise classeur.ErreurClasseur("Le fichier est ouvert dans Excel")
    monkeypatch.setattr(banques, "solde", lambda *a: 390.0)
    with monkeypatch.context() as m:
        m.setattr(classeur, "enregistrer", ouvert)
        assert "Soldes de Synthèse pas mis à jour : Le fichier est ouvert dans Excel" in synchro()
    assert solde() == 397.0

    appli.choisir_fichier(plan_essai(tmp_path / "ancien.xlsx", annee=an - 1))
    synchro()
    c = Classeur(tmp_path / "ancien.xlsx")
    assert classeur.valeur(c, "Synthèse", "E19") == 500.0  # le solde d'aujourd'hui ne va pas dans le plan d'une autre année
