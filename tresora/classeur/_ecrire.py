from datetime import datetime

from tresora import classeur


def _ecrire(cl, r, op):
    classeur._ecrire_cellule(cl, r, "Date", datetime.combine(op["date"], datetime.min.time())).number_format = "dd/mm/yyyy"
    classeur._ecrire_cellule(cl, r, "Compte", op["compte"])
    classeur._ecrire_cellule(cl, r, "Libellé", op["libelle"])
    classeur._ecrire_cellule(cl, r, "Catégorie", op["categorie"] or None)
    classeur._ecrire_cellule(cl, r, "Rentrée (€)", op["montant"] if op["montant"] > 0 else None)
    classeur._ecrire_cellule(cl, r, "Dépense (€)", -op["montant"] if op["montant"] < 0 else None)
    classeur._ecrire_cellule(cl, r, "Remarque", op["remarque"] or None)
    classeur._ecrire_cellule(cl, r, "À exclure ?", "Oui" if op["maman"] or op["categorie"] == classeur.VIREMENT else None)
    if not classeur.prevu_calcule(cl):
        classeur._ecrire_cellule(cl, r, cl.col_prevu, op.get("prevu_saisi") or "Non")
