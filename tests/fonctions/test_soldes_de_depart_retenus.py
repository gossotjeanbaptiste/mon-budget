from datetime import date

import openpyxl
import pytest

import tresora.app as appli
from tresora import classeur
from tresora.classeur import Classeur


def test_soldes_de_depart_retenus(plan):
    wb = openpyxl.load_workbook(plan)
    wb["Synthèse"]["E2"] = 650 - 1123.51  # Synthèse d'accord avec les opérations
    wb.save(plan)
    bons = {"Compte courant": -623.51, "Livret jeune": 100.0, "Livret A": 50.0}
    assert appli.departs(Classeur(plan)) == bons == appli.lire_config()["departs"]["2026"]

    c = Classeur(plan)  # nouvelles opérations, sans recopier les soldes dans Synthèse
    op = {"date": date(2026, 3, 1), "compte": "Compte courant", "libelle": "Cadeau", "categorie": "",
          "montant": 30.0, "remarque": "", "maman": False}
    classeur.ajouter(c, op)
    classeur.ajouter_virement(c, {"date": op["date"], "de": "Compte courant", "vers": "Livret A", "montant": 10.0, "remarque": ""})
    r = classeur.resume(c, appli.departs(c))
    assert r["evolution"][-1][3:] == (520.0, 100.0, 60.0)
    assert sum(r["evolution"][-1][3:]) == pytest.approx(r["total"])

    c.wb["Synthèse"]["E2"] = 999  # autre plan de la même année : les soldes retenus ne vont pas
    assert appli.departs(c) == classeur.departs_synthese(c)
    assert appli.lire_config()["departs"]["2026"] == bons
