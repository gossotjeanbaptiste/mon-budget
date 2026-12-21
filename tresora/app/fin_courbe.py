from datetime import date


def fin_courbe(evolution, annee):
    """La courbe s'arrête à aujourd'hui (ou à la dernière opération si elle est plus tard)."""
    return max(evolution[-1][0], min(date.today(), date(annee, 12, 31)))
