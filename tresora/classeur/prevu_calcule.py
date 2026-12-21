from tresora import classeur


def prevu_calcule(cl):
    """En 2027, « Prévu ? » se calcule tout seul ; en 2026 il se choisit à la main."""
    r0, _ = classeur.bornes(cl)
    v = cl.ws.cell(r0 + 1, cl.col[cl.col_prevu]).value
    return isinstance(v, str) and v.startswith("=")
