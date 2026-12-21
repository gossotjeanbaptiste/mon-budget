import openpyxl


def _lignes_table(cl, ws, nom):
    t = ws.tables[nom]
    (c0, r0), (c1, r1) = [openpyxl.utils.cell.coordinate_from_string(x) for x in t.ref.split(":")]
    c0, c1 = openpyxl.utils.column_index_from_string(c0), openpyxl.utils.column_index_from_string(c1)
    tetes = [ws.cell(r0, c).value for c in range(c0, c1 + 1)]
    return [(r, {h: ws.cell(r, c0 + i) for i, h in enumerate(tetes)}) for r in range(r0 + 1, r1 + 1)]
