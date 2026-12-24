from tresora import classeur


def noter_soldes(cl, soldes):
    """Écrit des soldes ({compte: montant}) dans « Contrôle avec la banque » de Synthèse ; vrai si une case a changé.
    Un renvoi vers les soldes du 1er janvier (plan 2027) devient un nombre : la case de départ, elle, ne bouge pas."""
    change = False
    for compte, montant in soldes.items():
        case = classeur.CASES_SOLDES[compte]
        cellule = cl.wb["Synthèse"][case]
        if "(" in str(cellule.value):
            continue  # formule de calcul : elle suit déjà les opérations
        if cellule.value is None or abs(classeur.valeur(cl, "Synthèse", case) - montant) >= 0.005:
            cellule.value = round(montant, 2)
            change = True
    return change
