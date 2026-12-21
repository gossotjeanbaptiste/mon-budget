from tresora import classeur
from tresora.classeur import Classeur
from aides import op


def test_ajout_modif_suppression_2027(f27, tmp_path):
    c = Classeur(f27)
    moi0, n0 = classeur.resume(c)["moi"], len(classeur.operations(c))
    classeur.ajouter(c, op())
    classeur.ajouter(c, op(libelle="Spotify", montant=-7.07, categorie="Abonnements"))
    classeur.ajouter(c, op(libelle="Lidl", montant=-30.0, maman=True))
    classeur.enregistrer(c, tmp_path / "sauv")

    c = Classeur(f27)
    r = classeur.resume(c)
    assert len(classeur.operations(c)) == n0 + 3
    assert r["moi"] == round(moi0 - 12.4 - 7.07, 2)
    assert next(x for x in r["charges"] if x["nom"] == "Spotify")["fait"] == 7.07
    r0, r1 = classeur.bornes(c)
    assert c.table.ref == f"A1:J{r1}" and r1 - r0 == n0 + 3
    # formules de tableau recopiées, listes déroulantes remises (dont les catégories)
    assert str(c.ws.cell(r1, 2).value).startswith("=IF(") and str(c.ws.cell(r1, 8).value).startswith("=IF(")
    assert any("Par catégorie" in (d.formula1 or "") for d in c.ws.data_validations.dataValidation)
    assert len(list((tmp_path / "sauv").glob("*.xlsx"))) == 1

    ligne = next(o["ligne"] for o in classeur.operations(c) if o["libelle"] == "McDonald's")
    classeur.modifier(c, ligne, op(montant=-20.0))
    classeur.supprimer(c, next(o["ligne"] for o in classeur.operations(c) if o["libelle"] == "Lidl"))
    classeur.enregistrer(c, tmp_path / "sauv")
    c = Classeur(f27)
    assert [o["libelle"] for o in classeur.operations(c)][-2:] == ["McDonald's", "Spotify"]
    assert classeur.resume(c)["moi"] == round(moi0 - 20 - 7.07, 2)
