from tresora import classeur
from tresora.classeur import Classeur
from aides import op


def test_modifier_efface_vraiment(f27, tmp_path):
    c = Classeur(f27)
    r = classeur.ajouter(c, op(remarque="En attente de débit", categorie="Repas, cafés, snacks"))
    classeur.modifier(c, r, op(remarque="", categorie=""))
    classeur.enregistrer(c, tmp_path)
    o = next(o for o in classeur.operations(Classeur(f27)) if o["ligne"] == r)
    assert o["remarque"] == "" and o["categorie"] == "Sans catégorie"
