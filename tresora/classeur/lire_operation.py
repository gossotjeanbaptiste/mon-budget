from datetime import date

from tresora import classeur


def lire_operation(form, annee, prevu_manuel):
    """Vérifie le formulaire et renvoie une opération propre, ou lève ErreurClasseur."""
    try:
        d = date.fromisoformat(form.get("date", ""))
    except ValueError:
        raise classeur.ErreurClasseur("La date n'est pas valide.")
    if d.year != annee:
        raise classeur.ErreurClasseur(f"La date doit être en {annee}, comme le fichier.")
    libelle = (form.get("libelle") or "").strip()
    if not libelle or len(libelle) > 120:
        raise classeur.ErreurClasseur("Le libellé est obligatoire (120 caractères au plus).")
    m = (form.get("montant") or "").replace(",", ".").replace(" ", "").replace("€", "")
    try:
        montant = round(float(m), 2)
    except ValueError:
        raise classeur.ErreurClasseur("Le montant n'est pas un nombre.")
    if not 0 < montant < 1_000_000:
        raise classeur.ErreurClasseur("Le montant doit être positif.")
    compte = form.get("compte")
    if compte not in classeur.COMPTES:
        raise classeur.ErreurClasseur("Choisis un compte dans la liste.")
    op = {"date": d, "compte": compte, "libelle": libelle, "categorie": (form.get("categorie") or "").strip(),
          "montant": montant if form.get("sens") == "rentree" else -montant,
          "remarque": (form.get("remarque") or "").strip()[:200], "maman": form.get("maman") == "on"}
    if prevu_manuel:
        op["prevu_saisi"] = form.get("prevu") if form.get("prevu") in ("Oui", "Non", "Probable") else "Non"
    return op
