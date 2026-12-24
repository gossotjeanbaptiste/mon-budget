import re


def nombre(v):
    if v is None or v == "":
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(re.sub(r"[\s€]", "", str(v)).replace(",", "."))
    except ValueError:
        return 0.0
