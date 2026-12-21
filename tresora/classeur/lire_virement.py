from datetime import date

from tresora import classeur


def lire_virement(form, annee):
    """Vérifie le formulaire de virement entre mes comptes, ou lève ErreurClasseur."""
    try:
        d = date.fromisoformat(form.get("date", ""))
    except ValueError:
        raise classeur.ErreurClasseur("La date n'est pas valide.")
    if d.year != annee:
        raise classeur.ErreurClasseur(f"La date doit être en {annee}, comme le fichier.")
    try:
        montant = round(float((form.get("montant") or "").replace(",", ".").replace(" ", "").replace("€", "")), 2)
    except ValueError:
        raise classeur.ErreurClasseur("Le montant n'est pas un nombre.")
    if not 0 < montant < 1_000_000:
        raise classeur.ErreurClasseur("Le montant doit être positif.")
    de, vers = form.get("de"), form.get("vers")
    if de not in classeur.COMPTES or vers not in classeur.COMPTES:
        raise classeur.ErreurClasseur("Choisis les deux comptes dans la liste.")
    if de == vers:
        raise classeur.ErreurClasseur("Les deux comptes doivent être différents.")
    return {"date": d, "montant": montant, "de": de, "vers": vers, "remarque": (form.get("remarque") or "").strip()[:200]}
