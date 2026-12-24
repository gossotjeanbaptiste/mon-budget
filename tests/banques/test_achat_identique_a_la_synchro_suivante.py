from datetime import date

from tresora import banques
from aides import ops_du_plan


def test_achat_identique_a_la_synchro_suivante():
    """Un café lundi, validé ; le même mercredi arrive à la synchro d'après : il doit être proposé."""
    lundi, mercredi = (banques._candidat(k, date(2026, 3, j), "CAFE", -2.1, "Compte courant", "banque") for k, j in (("a", 2), ("b", 4)))
    etat = banques.charger("/dossier/absent")
    etat["vus"].append("a")
    plan = ops_du_plan((date(2026, 3, 2), "Café", "", -2.1))
    assert banques.trier([mercredi, lundi], etat, plan, 2026) == (1, 0, 0)
    assert [a["cle"] for a in etat["a_valider"]] == ["b"]
