"""Plan financier factice, construit comme le vrai plan 2026 : les tests tournent partout, même sans les vrais fichiers."""
from datetime import datetime

import openpyxl
from openpyxl.worksheet.table import Table

COLONNES = ["Date", "Mois", "Compte", "Libellé", "Catégorie", "Rentrée (€)", "Dépense (€)", "Dans le plan ?", "Remarque",
            "À exclure ?", "Libellé banque"]
CATEGORIES = ["Courses", "Abonnements", "Salaire", "Jeux et loisirs"]


def plan_essai(chemin, annee=2026, ops=None, soldes=(100.0, 500.0, 50.0)):
    """ops : (jour, mois, compte, libellé, catégorie, montant signé, « À exclure ? »). soldes : banque LJ, CC, LA."""
    ops = ops if ops is not None else [
        (5, 1, "Compte courant", "Salaire janvier", "Salaire", 1200.0, ""),
        (6, 1, "Compte courant", "Lidl", "Courses", -45.5, ""),
        (7, 2, "Compte courant", "Spotify", "Abonnements", -10.99, ""),
        (8, 2, "Compte courant", "Courses pour un proche", "Courses", -20.0, "Oui"),
    ]
    wb = openpyxl.Workbook()
    wb.active.title = "Synthèse"
    syn = wb["Synthèse"]
    syn["E2"] = sum(soldes)
    for r, v in zip((18, 19, 20), soldes):
        syn[f"E{r}"] = v
    cat = wb.create_sheet("Par catégorie")
    cat["A1"] = "Catégorie"
    for i, nom in enumerate(CATEGORIES + ["Sans catégorie", "Total"], start=2):
        cat.cell(i, 1, nom)
    ws = wb.create_sheet("Opérations")
    ws.append(COLONNES)
    lignes = ops or [None]  # un tableau Excel garde au moins une ligne
    for o in lignes:
        if o is None:
            ws.append([None, "=MONTH(TabOperations[[#This Row],[Date]])"] + [None] * 9)
            continue
        jour, mois, compte, lib, categorie, montant, exclure = o
        ws.append([datetime(annee, mois, jour), "=MONTH(TabOperations[[#This Row],[Date]])", compte, lib, categorie,
                   montant if montant > 0 else None, -montant if montant < 0 else None, "Non", None, exclure or None, None])
    ws.add_table(Table(displayName="TabOperations", ref=f"A1:K{len(lignes) + 1}"))
    wb.save(chemin)
    return chemin
