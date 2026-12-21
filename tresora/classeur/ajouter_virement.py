from tresora import classeur


def ajouter_virement(cl, v):
    """Un virement = une sortie sur le compte de départ + une entrée sur le compte d'arrivée, le même jour."""
    base = {"date": v["date"], "categorie": classeur.VIREMENT, "remarque": v["remarque"], "maman": False, "prevu_saisi": "Non"}
    classeur.ajouter(cl, {**base, "compte": v["de"], "libelle": f"Virement vers {v['vers']}", "montant": -v["montant"]})
    classeur.ajouter(cl, {**base, "compte": v["vers"], "libelle": f"Virement depuis {v['de']}", "montant": v["montant"]})
