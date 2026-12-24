from datetime import date

import openpyxl

import tresora.app as appli
from tresora import classeur
from tresora.classeur import Classeur


def test_soldes_de_synthese_suivent_les_operations(plan):
    def soldes():
        syn = openpyxl.load_workbook(plan)["Synthèse"]
        return [syn[c].value for c in ("E18", "E19", "E20")]

    wb = openpyxl.load_workbook(plan)
    wb.create_sheet("Départ")["A1"] = 500.0
    wb["Synthèse"]["E19"] = "='Départ'!A1"  # comme en 2027 : renvoi vers le solde du 1er janvier
    wb["Synthèse"]["E20"] = None  # solde jamais recopié
    wb.save(plan)

    c = Classeur(plan)
    ecart = classeur.resume(c)["ecart"]
    op = {"date": date(2026, 3, 1), "compte": "Compte courant", "libelle": "Pain", "categorie": "", "montant": -2.1, "remarque": "", "maman": False}
    classeur.ajouter(c, op)
    classeur.ajouter(c, op | {"libelle": "Caution", "montant": -30.0, "remarque": "En attente de débit"})  # la banque ne l'a pas retirée
    classeur.ajouter_virement(c, {"date": op["date"], "de": "Compte courant", "vers": "Livret jeune", "montant": 10.0, "remarque": ""})
    classeur.enregistrer(c, appli.SAUVEGARDES)
    classeur.enregistrer(c, appli.SAUVEGARDES)  # pas compté deux fois
    assert soldes() == [110.0, 487.9, None]
    assert openpyxl.load_workbook(plan)["Départ"]["A1"].value == 500.0  # le solde de départ ne bouge jamais
    c = Classeur(plan)
    assert classeur.resume(c)["ecart"] == ecart  # un écart déjà là n'est pas masqué

    ligne = next(o["ligne"] for o in classeur.operations(c) if o["libelle"] == "Caution")
    classeur.modifier(c, ligne, op | {"libelle": "Caution", "montant": -30.0})  # débitée
    classeur.enregistrer(c, appli.SAUVEGARDES)
    assert soldes() == [110.0, 457.9, None]
    c = Classeur(plan)
    classeur.supprimer(c, ligne)
    classeur.enregistrer(c, appli.SAUVEGARDES)
    assert soldes() == [110.0, 487.9, None]

    c = Classeur(plan)
    c.wb["Synthèse"]["E18"] = "=SUM(B1:B2)"  # formule de calcul : gardée
    assert not classeur.noter_soldes(c, {"Livret jeune": 5.0, "Compte courant": 487.9})
