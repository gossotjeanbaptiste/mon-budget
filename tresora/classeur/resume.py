from datetime import date

from tresora import classeur


def resume(cl):
    ops = classeur.operations(cl)
    miens = [o for o in ops if not o["maman"] and not o["virement"]]
    syn = "Synthèse"
    if cl.plan:
        depart = classeur._lignes_table(cl, cl.wb[cl.plan], "TabDepart")
        soldes = [classeur.valeur(cl, cl.plan, c["Montant"].coordinate) for _, c in depart]
        total_debut, maman_debut = sum(soldes[:3]), soldes[3] if len(soldes) > 3 else 0.0
    else:
        total_debut, maman_debut = classeur.valeur(cl, syn, "E2"), 0.0
    moi = round(total_debut - classeur.MINIMUMS - maman_debut + sum(o["montant"] for o in miens), 2)

    # Solde de départ de chaque compte : donné en 2027 ; en 2026, retrouvé à partir des soldes
    # en banque recopiés dans Synthèse, moins les opérations déjà débitées de l'année.
    if cl.plan:
        noms = [str(next(iter(c.values())).value or "") for _, c in depart]
        dep = {k: sum(v for n, v in zip(noms, soldes) if n.startswith(k)) for k in classeur.COMPTES}
    else:
        banque_cpt = dict(zip(["Livret jeune", "Compte courant", "Livret A"], (classeur.valeur(cl, syn, f"E{r}") for r in (18, 19, 20))))
        dep = {k: banque_cpt[k] - sum(o["montant"] for o in ops if o["compte"] == k and not classeur._en_attente(o)) for k in classeur.COMPTES}

    # Soldes jour par jour (après les opérations du jour) :
    # (date, à moi, total sur mes comptes, puis un solde par compte dans l'ordre de COMPTES).
    m, t, cpt = total_debut - classeur.MINIMUMS - maman_debut, total_debut, dict(dep)
    evolution = [classeur._point(date(classeur.annee(cl), 1, 1), m, t, cpt)]
    for o in sorted((o for o in ops if o["date"]), key=lambda o: o["date"]):
        t += o["montant"]
        m += 0 if o["maman"] or o["virement"] else o["montant"]
        if o["compte"] in cpt:
            cpt[o["compte"]] += o["montant"]
        if len(evolution) > 1 and evolution[-1][0] == o["date"]:
            evolution.pop()
        evolution.append(classeur._point(o["date"], m, t, cpt))
    total = round(total_debut + sum(o["montant"] for o in ops), 2)

    rentrees, charges = classeur._prevus(cl)
    for x in rentrees:
        x["fait"] = round(sum(o["montant"] for o in miens if o["montant"] > 0 and classeur._lie(x["nom"], o)), 2)
    for x in charges:
        x["fait"] = round(-sum(o["montant"] for o in miens if o["montant"] < 0 and classeur._lie(x["nom"], o)), 2)
    a_recevoir = sum(max(0, round(x["prevu"] - x["fait"], 2)) for x in rentrees)
    a_payer = sum(max(0, round(x["prevu"] - x["fait"], 2)) for x in charges)

    en_attente = -sum(o["montant"] for o in ops if classeur._en_attente(o))
    banque = round(sum(classeur.valeur(cl, syn, f"E{r}") for r in (18, 19, 20)) - en_attente, 2)

    mois = [{"nom": classeur.MOIS[i], "entree": 0.0, "sortie": 0.0} for i in range(12)]
    cats = {}
    for o in miens:
        if o["mois"]:
            mois[o["mois"] - 1]["entree" if o["montant"] > 0 else "sortie"] += abs(o["montant"])
        if o["montant"] < 0:
            cats[o["categorie"]] = cats.get(o["categorie"], 0) - o["montant"]
    return {
        "annee": classeur.annee(cl), "moi": moi, "maman": round(total - classeur.MINIMUMS - moi, 2), "total": total,
        "fin": round(moi + a_recevoir - a_payer, 2) if cl.plan else None,
        "banque": banque, "ecart": round(banque - total, 2),
        "mois": mois, "categories": sorted(cats.items(), key=lambda kv: -kv[1]),
        "rentrees": rentrees, "charges": charges, "nb_ops": len(ops), "evolution": evolution,
    }
