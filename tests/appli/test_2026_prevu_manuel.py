from datetime import date

from tresora import classeur
from tresora.classeur import Classeur
from aides import op


def test_2026_prevu_manuel(f26, tmp_path):
    c = Classeur(f26)
    assert not classeur.prevu_calcule(c)
    moi0 = classeur.resume(c)["moi"]
    classeur.ajouter(c, op(date=date(2026, 12, 17), prevu_saisi="Oui", montant=-5.0))
    classeur.enregistrer(c, tmp_path)
    c = Classeur(f26)
    dern = classeur.operations(c)[-1]
    assert dern["prevu_saisi"] == "Oui" and classeur.resume(c)["moi"] == round(moi0 - 5, 2)
