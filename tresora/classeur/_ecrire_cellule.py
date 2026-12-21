def _ecrire_cellule(cl, r, nom, v):
    cellule = cl.ws.cell(r, cl.col[nom])
    cellule.value = v  # ws.cell(r, c, None) laisserait l'ancienne valeur : une remarque effacée doit l'être vraiment
    if isinstance(v, str) and v.startswith("="):
        cellule.data_type = "s"  # un libellé venu de la banque (« =HYPERLINK(...) ») reste du texte, jamais une formule
    return cellule
