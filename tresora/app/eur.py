def eur(v):
    if v is None:
        return "—"
    s = f"{abs(v):,.2f}".replace(",", " ").replace(".", ",")
    return ("−" if v < -0.004 else "") + s + " €"
