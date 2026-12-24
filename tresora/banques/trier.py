from datetime import date

from tresora import banques


def trier(candidats, etat, ops_plan, annee):
    """Ajoute à « à valider » ce qui est nouveau ; renvoie (ajoutés, déjà dans le plan, hors de l'année)."""
    vus = set(etat["vus"]) | {a["cle"] for a in etat["a_valider"]}
    # chaque opération du plan ne peut couvrir qu'un seul candidat ; ±3 jours car la banque passe souvent l'opération plus tard
    libres = [o for o in ops_plan if o["date"]]
    ajoutes = deja = hors = 0
    # d'abord les opérations déjà vues : leur ligne du plan est prise, un nouvel achat identique ne peut pas s'y cacher
    for c in sorted(candidats, key=lambda c: (c["cle"] not in etat["vus"], c["date"])):
        d = date.fromisoformat(c["date"])
        if c["cle"] in vus:
            if c["cle"] in etat["vus"] and (pareil := banques._pareilles(c, d, libres)):
                libres.remove(pareil[0])
            continue
        if d.year != annee:
            hors += 1
            continue
        if pareil := banques._pareilles(c, d, libres):
            libres.remove(pareil[0])
            deja += 1
            etat["vus"].append(c["cle"])
            continue
        etat["a_valider"].append({**c, "categorie": banques.deviner_livret(c["libelle"], c["compte"]) or banques.deviner_categorie(c["libelle"], ops_plan)})
        vus.add(c["cle"])
        ajoutes += 1
    del etat["vus"][:-5000]  # la mémoire des opérations déjà vues ne grossit pas sans fin
    return ajoutes, deja, hors
