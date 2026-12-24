from datetime import date
from openpyxl.worksheet.datavalidation import DataValidation

from tresora import classeur


def _validations(cl):
    """openpyxl perd la liste des catégories en enregistrant : on remet toutes les listes."""
    r0, r1 = classeur.bornes(cl)
    cl.ws.data_validations.dataValidation = []
    an = classeur.annee(cl)
    cat, noms = cl.wb["Par catégorie"], set(classeur.categories(cl))
    fin_cat = max((r for r in range(2, cat.max_row + 1) if cat.cell(r, 1).value in noms), default=2)
    dv = [
        DataValidation(type="date", operator="between", formula1=str((date(an, 1, 1) - date(1899, 12, 30)).days),
                       formula2=str((date(an, 12, 31) - date(1899, 12, 30)).days), allow_blank=True,
                       error=f"Mets une date de {an} (jj/mm/aaaa).", showErrorMessage=True, sqref=classeur._plage(cl, "Date", r0, r1)),
        DataValidation(type="list", formula1='"' + ",".join(classeur.COMPTES) + '"', allow_blank=True, sqref=classeur._plage(cl, "Compte", r0, r1)),
        DataValidation(type="list", formula1=f"'Par catégorie'!$A$2:$A${fin_cat}", allow_blank=True, sqref=classeur._plage(cl, "Catégorie", r0, r1)),
        DataValidation(type="list", formula1='"Oui,Non"', allow_blank=True, sqref=classeur._plage(cl, "À exclure ?", r0, r1)),
    ]
    if not classeur.prevu_calcule(cl):
        dv.append(DataValidation(type="list", formula1='"Oui,Non,Probable"', allow_blank=True, sqref=classeur._plage(cl, cl.col_prevu, r0, r1)))
    for d in dv:
        cl.ws.add_data_validation(d)
