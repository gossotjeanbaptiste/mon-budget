import re


def _montant(s):
    s = re.sub(r"[\s\u00a0\u202f€]|EUR", "", s or "")
    if "," in s and "." in s:
        s = s.replace(".", "") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    s = s.replace(",", ".")
    if s.startswith("+"):
        s = s[1:]
    return float(s) if re.fullmatch(r"-?\d+(\.\d+)?", s) else None
