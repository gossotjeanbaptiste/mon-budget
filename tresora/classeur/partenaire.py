from tresora import classeur


def partenaire(cl, r):
    """L'autre ligne d'un virement : même jour, montant opposé, de préférence chaque compte cité dans le libellé de l'autre, puis la plus proche. None sinon."""
    ops = classeur.operations(cl)
    o = next((o for o in ops if o["ligne"] == r), None)
    if not o or not o["virement"]:
        return None
    autres = [x for x in ops if x["virement"] and x["compte"] != o["compte"] and x["date"] == o["date"] and x["montant"] == -o["montant"]]
    return min(autres, key=lambda x: ((x["compte"] not in o["libelle"]) + (o["compte"] not in x["libelle"]), abs(x["ligne"] - r)))["ligne"] if autres else None
