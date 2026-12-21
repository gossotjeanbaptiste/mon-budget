from datetime import date


def op(**k):
    base = {"date": date(2027, 1, 10), "compte": "Compte courant", "libelle": "McDonald's", "categorie": "Repas, cafés, snacks",
            "montant": -12.4, "remarque": "", "maman": False}
    return base | k
