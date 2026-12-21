def categories(cl):
    ws = cl.wb["Par catégorie"]
    out = []
    for r in range(2, ws.max_row + 1):
        v = ws.cell(r, 1).value
        if v == "Total":
            break
        if v not in (None, "Sans catégorie"):
            out.append(str(v))
    return out
