from datetime import date


def _debite(p, b):
    """La version débitée b correspond à l'opération en attente p : même compte, même montant, 0 à 10 jours plus tard."""
    return b["compte"] == p["compte"] and b["montant"] == p["montant"] and 0 <= (date.fromisoformat(b["date"]) - date.fromisoformat(p["date"])).days <= 10
