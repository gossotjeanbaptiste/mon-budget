from datetime import date

from tresora import banques
from tresora import classeur


def _lire_date_montant(form, annee):
    """Date et montant d'un formulaire, vérifiés, ou lève ErreurClasseur."""
    try:
        d = date.fromisoformat(form.get("date", ""))
    except ValueError:
        raise classeur.ErreurClasseur("La date n'est pas valide.")
    if d.year != annee:
        raise classeur.ErreurClasseur(f"La date doit être en {annee}, comme le fichier.")
    montant = banques._montant(form.get("montant"))
    if montant is None:
        raise classeur.ErreurClasseur("Le montant n'est pas un nombre.")
    if not 0 < round(montant, 2) < 1_000_000:
        raise classeur.ErreurClasseur("Le montant doit être positif.")
    return d, round(montant, 2)
