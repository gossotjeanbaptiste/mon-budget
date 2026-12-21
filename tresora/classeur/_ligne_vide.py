def _ligne_vide(cl, r):
    return all(cl.ws.cell(r, cl.col[n]).value in (None, "") for n in ("Date", "Libellé", "Rentrée (€)", "Dépense (€)"))
