from datetime import date

from tresora import banques


def test_candidat_libelle_propre():
    o = banques._candidat("k", date(2026, 1, 1), "  CARTE \n  LIDL  " + "x" * 200, -1.234, "Livret A", "relevé")
    assert o["libelle"].startswith("CARTE LIDL") and len(o["libelle"]) == 120 and o["montant"] == -1.23
    assert banques._candidat("k", date(2026, 1, 1), "   ", 1, "Livret A", "relevé")["libelle"] == "Sans libellé"
