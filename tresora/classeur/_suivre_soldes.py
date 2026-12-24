from tresora import classeur


def _suivre_soldes(cl):
    """Le solde de chaque compte bouge comme ses opérations débitées depuis l'ouverture du plan.
    Un écart déjà là reste donc visible ; une case vide (soldes jamais recopiés) le reste."""
    avant, cl.debites = cl.debites, classeur._debites(cl)
    classeur.noter_soldes(cl, {
        k: classeur.valeur(cl, "Synthèse", case) + cl.debites[k] - avant[k] for k, case in classeur.CASES_SOLDES.items()
        if cl.debites[k] != avant[k] and cl.wb["Synthèse"][case].value is not None
        and "(" not in str(cl.wb["Synthèse"][case].value)})
