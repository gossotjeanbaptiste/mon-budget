from datetime import date

from tresora import banques
from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli
from aides import texte


def test_valider_ignorer_et_proche(plan, client):
    etat = banques.charger(appli.BANQUES)
    for cle, lib in (("i1", "A IGNORER"), ("k1", "POUR MAMAN")):
        etat["a_valider"].append(banques._candidat(cle, date(2026, 3, 1), lib, -5.0, "Compte courant", "banque") | {"categorie": ""})
    banques.enregistrer(appli.BANQUES, etat)
    assert "Coche au moins" in texte(client.post("/banques/valider", data={"csrf": client.jeton}, follow_redirects=True))
    assert "1 opération ignorée" in texte(client.post("/banques/valider", data={"csrf": client.jeton, "action": "ignorer",
                                                                               "choix": "i1"}, follow_redirects=True))
    client.post("/banques/valider", data={"csrf": client.jeton, "action": "ajouter", "choix": "k1", "categorie_k1": "Catégorie pirate",
                                          "proche_k1": "on"})
    o = next(o for o in classeur.operations(Classeur(plan)) if o["libelle"] == "POUR MAMAN")
    assert o["maman"] and o["categorie"] == "Sans catégorie"  # une catégorie inconnue n'est pas écrite
    etat = banques.charger(appli.BANQUES)
    assert etat["a_valider"] == [] and {"i1", "k1"} <= set(etat["vus"])
    assert all(o["libelle"] != "A IGNORER" for o in classeur.operations(Classeur(plan)))
