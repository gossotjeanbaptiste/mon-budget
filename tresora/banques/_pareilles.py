def _pareilles(c, d, ops_plan):
    """Opérations du plan qui peuvent être l'opération bancaire c du jour d : même compte, même montant, à 3 jours près ; la plus proche d'abord."""
    return sorted((o for o in ops_plan if o["compte"] == c["compte"] and round(o["montant"], 2) == c["montant"]
                   and abs((o["date"] - d).days) <= 3), key=lambda o: abs((o["date"] - d).days))
