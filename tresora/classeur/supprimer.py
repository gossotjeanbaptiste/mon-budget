from tresora import classeur


def supprimer(cl, r):
    classeur._verifier_ligne(cl, r)
    r0, r1 = classeur.bornes(cl)
    if r1 == r0 + 1:  # un tableau Excel garde au moins une ligne
        for n in ("Date", "Compte", "Libellé", "Catégorie", "Rentrée (€)", "Dépense (€)", "Remarque", "À exclure ?"):
            cl.ws.cell(r, cl.col[n]).value = None
        if not classeur.prevu_calcule(cl):
            cl.ws.cell(r, cl.col[cl.col_prevu]).value = None
        return
    cl.ws.delete_rows(r)
    classeur._redimensionner(cl, r1 - 1)
