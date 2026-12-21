from datetime import date

from tresora import banques


def test_mot_cle_et_categorie():
    assert banques._mot_cle("CARTE X4821 LIDL 17/12") == "lidl" and banques._mot_cle("CB 12/03") == ""
    ops = [{"ligne": 2, "date": date(2026, 1, 1), "libelle": "Lidl", "categorie": "Courses"},
           {"ligne": 3, "date": date(2026, 2, 1), "libelle": "Lidl", "categorie": "Sans catégorie"}]
    assert banques.deviner_categorie("CARTE LIDL", ops) == "Courses" and banques.deviner_categorie("CB", ops) == ""
