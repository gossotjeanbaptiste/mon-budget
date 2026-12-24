from tresora import classeur


def lire_virement(form, annee):
    """Vérifie le formulaire de virement entre mes comptes, ou lève ErreurClasseur."""
    d, montant = classeur._lire_date_montant(form, annee)
    de, vers = form.get("de"), form.get("vers")
    if de not in classeur.COMPTES or vers not in classeur.COMPTES:
        raise classeur.ErreurClasseur("Choisis les deux comptes dans la liste.")
    if de == vers:
        raise classeur.ErreurClasseur("Les deux comptes doivent être différents.")
    return {"date": d, "montant": montant, "de": de, "vers": vers, "remarque": (form.get("remarque") or "").strip()[:200]}
