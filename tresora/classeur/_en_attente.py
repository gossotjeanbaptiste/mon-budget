def _en_attente(o):
    """Opération notée « En attente de débit » : la banque ne l'a pas encore retirée du solde."""
    return "attente de débit" in o["remarque"].lower()
