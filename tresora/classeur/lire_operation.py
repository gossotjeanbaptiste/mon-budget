from tresora import classeur


def lire_operation(form, annee, prevu_manuel):
    """Vérifie le formulaire et renvoie une opération propre, ou lève ErreurClasseur."""
    d, montant = classeur._lire_date_montant(form, annee)
    libelle = (form.get("libelle") or "").strip()
    if not libelle or len(libelle) > 120:
        raise classeur.ErreurClasseur("Le libellé est obligatoire (120 caractères au plus).")
    compte = form.get("compte")
    if compte not in classeur.COMPTES:
        raise classeur.ErreurClasseur("Choisis un compte dans la liste.")
    op = {"date": d, "compte": compte, "libelle": libelle, "categorie": (form.get("categorie") or "").strip(),
          "montant": montant if form.get("sens") == "rentree" else -montant,
          "remarque": (form.get("remarque") or "").strip()[:200], "maman": form.get("maman") == "on"}
    if prevu_manuel:
        op["prevu_saisi"] = form.get("prevu") if form.get("prevu") in ("Oui", "Non", "Probable") else "Non"
    return op
