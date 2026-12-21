import re


def _redimensionner(cl, derniere):
    debut = cl.table.ref.split(":")[0]
    fin_col = re.sub(r"\d+", "", cl.table.ref.split(":")[1])
    cl.table.ref = f"{debut}:{fin_col}{derniere}"
    if cl.table.autoFilter is not None:
        cl.table.autoFilter.ref = cl.table.ref
