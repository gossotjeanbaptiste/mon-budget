from tresora import classeur


def _prevus(cl):
    """Lignes de rentrées et de charges prévues (fichier 2027 seulement)."""
    if not cl.plan:
        return [], []
    ws = cl.wb[cl.plan]
    rentrees = [{"nom": str(c["Raison"].value), "prevu": classeur.valeur(cl, cl.plan, c["Prévu sur l'année"].coordinate)}
                for _, c in classeur._lignes_table(cl, ws, "TabRentrees") if c["Raison"].value]
    charges = [{"nom": str(c["Quoi payer"].value),
                "prevu": round(classeur.valeur(cl, cl.plan, c["Montant par mois"].coordinate)
                               * classeur.valeur(cl, cl.plan, c["Nombre de mois"].coordinate), 2)}
               for _, c in classeur._lignes_table(cl, ws, "TabCharges") if c["Quoi payer"].value]
    return rentrees, charges
