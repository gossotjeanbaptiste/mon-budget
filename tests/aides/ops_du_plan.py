def ops_du_plan(*ops):
    return [{"ligne": i + 10, "date": d, "compte": "Compte courant", "libelle": lib, "categorie": cat, "montant": m}
            for i, (d, lib, cat, m) in enumerate(ops)]
