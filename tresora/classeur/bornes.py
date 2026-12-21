import openpyxl


def bornes(cl):
    (_, r0), (_, r1) = [openpyxl.utils.cell.coordinate_from_string(x) for x in cl.table.ref.split(":")]
    return r0, r1
