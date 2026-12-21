from tresora import classeur
from tresora.classeur import Classeur
from aides import op


def test_supprimer_la_derniere_ligne_garde_le_tableau(f27, tmp_path):
    c = Classeur(f27)
    for o in list(classeur.operations(c)):
        classeur.supprimer(c, o["ligne"])
    classeur.ajouter(c, op())
    classeur.enregistrer(c, tmp_path)
    c = Classeur(f27)
    classeur.supprimer(c, classeur.operations(c)[0]["ligne"])
    classeur.enregistrer(c, tmp_path)
    c = Classeur(f27)
    assert classeur.operations(c) == [] and classeur.bornes(c)[1] == classeur.bornes(c)[0] + 1
