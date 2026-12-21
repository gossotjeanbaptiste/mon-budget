import math


def repartition(soldes, noms):
    """Anneau : part de chaque compte dans le total (un solde négatif compte pour 0 dans l'anneau)."""
    total = sum(max(v, 0) for v in soldes) or 1
    R, ecart = 70, 2  # 2 px de vide entre deux parts
    tour = 2 * math.pi * R
    parts, deja = [], 0.0
    for nom, v in zip(noms, soldes):
        longueur = tour * max(v, 0) / total
        parts.append({"nom": nom, "valeur": v, "pct": round(100 * max(v, 0) / total),
                      "dash": f"{max(longueur - ecart, 0):.2f} {tour:.2f}", "offset": f"{-deja:.2f}"})
        deja += longueur
    return {"R": R, "parts": parts}
