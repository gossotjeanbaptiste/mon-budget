from datetime import datetime

from tresora import classeur


def operations(cl):
    ops = []
    for r, c in classeur._lignes_table(cl, cl.ws, classeur.TABLE):
        d = c["Date"].value
        entree, sortie = (classeur.valeur(cl, classeur.FEUILLE, c[k].coordinate) for k in ("Rentrée (€)", "Dépense (€)"))
        if not isinstance(d, datetime) and not (entree or sortie):
            continue  # ligne vide
        d = d.date() if isinstance(d, datetime) else None
        ops.append({
            "ligne": r, "date": d, "mois": d.month if d else 0, "compte": c["Compte"].value or "",
            "libelle": str(c["Libellé"].value or ""), "categorie": c["Catégorie"].value or "Sans catégorie",
            "montant": round(entree - sortie, 2), "remarque": c["Remarque"].value or "",
            "maman": classeur.oui(c["À exclure ?"].value) and c["Catégorie"].value != classeur.VIREMENT,
            "virement": c["Catégorie"].value == classeur.VIREMENT, "prevu_saisi": c[cl.col_prevu].value,
        })
    return ops
