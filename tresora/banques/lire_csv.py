import csv
import io

from tresora import banques


def lire_csv(contenu, compte):
    """Relevé CSV de banque : colonnes date, libellé et montant (ou débit et crédit) trouvées par leur titre."""
    texte = banques._texte(contenu)
    sep = max(";,\t", key=lambda c: texte[:4000].count(c))
    lignes = list(csv.reader(io.StringIO(texte), delimiter=sep))
    for i, entete in enumerate(lignes[:30]):  # certaines banques mettent quelques lignes avant les titres
        noms = [banques._normal(c) for c in entete]
        col = lambda *mots: next((j for j, n in enumerate(noms) for m in mots if n.startswith(m)), None)  # noqa: E731
        c_date = col("dateoperation", "datedoperation", "date", "dateop")
        c_lib = col("libelle", "label", "description", "intitule", "detail", "nature", "operation")
        c_mt, c_deb, c_cre = col("montant", "amount", "valeur"), col("debit"), col("credit")
        if c_date is not None and c_lib is not None and (c_mt is not None or c_deb is not None or c_cre is not None):
            break
    else:
        raise banques.ErreurBanque("Je ne trouve pas les colonnes date, libellé et montant dans ce relevé.")
    out, deja = [], {}
    for ligne in lignes[i + 1:]:
        if len(ligne) <= max(x for x in (c_date, c_lib, c_mt, c_deb, c_cre) if x is not None):
            continue
        d = banques._date(ligne[c_date])
        if c_mt is not None:
            m = banques._montant(ligne[c_mt])
        else:
            deb = banques._montant(ligne[c_deb]) if c_deb is not None else None
            cre = banques._montant(ligne[c_cre]) if c_cre is not None else None
            m = (cre or 0) - abs(deb or 0) if (deb is not None or cre is not None) else None
        if not d or m is None or m == 0:
            continue
        base = (compte, d, round(m, 2), ligne[c_lib].strip())
        deja[base] = deja.get(base, 0) + 1  # deux achats identiques le même jour restent deux opérations
        out.append(banques._candidat(banques._cle("csv", *base, deja[base]), d, ligne[c_lib], m, compte, "relevé"))
    return out
