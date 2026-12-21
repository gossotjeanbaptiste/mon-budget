from datetime import date

from tresora import banques


def trier(candidats, etat, ops_plan, annee):
    """Ajoute à « à valider » ce qui est nouveau ; renvoie (ajoutés, déjà dans le plan, hors de l'année)."""
    vus = set(etat["vus"]) | {a["cle"] for a in etat["a_valider"]}
    # chaque opération du plan ne peut couvrir qu'un seul candidat ; ±3 jours car la banque passe souvent l'opération plus tard
    libres = [o for o in ops_plan if o["date"]]
    ajoutes = deja = hors = 0
    for c in sorted(candidats, key=lambda c: c["date"]):
        if c["cle"] in vus:
            continue
        d = date.fromisoformat(c["date"])
        if d.year != annee:
            hors += 1
            continue
        pareil = [o for o in libres if o["compte"] == c["compte"] and round(o["montant"], 2) == c["montant"]
                  and abs((o["date"] - d).days) <= 3]
        if pareil:
            libres.remove(min(pareil, key=lambda o: abs((o["date"] - d).days)))
            deja += 1
            etat["vus"].append(c["cle"])
            continue
        etat["a_valider"].append({**c, "categorie": banques.deviner_livret(c["libelle"], c["compte"]) or banques.deviner_categorie(c["libelle"], ops_plan)})
        vus.add(c["cle"])
        ajoutes += 1
    del etat["vus"][:-5000]  # la mémoire des opérations déjà vues ne grossit pas sans fin
    return ajoutes, deja, hors
