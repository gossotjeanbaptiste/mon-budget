from datetime import date

from tresora import banques
from aides import ops_du_plan


def test_trier_doublons_et_categorie():
    ops_plan = ops_du_plan((date(2027, 12, 16), "Lidl", "Courses", -23.4), (date(2027, 11, 2), "Spotify premium", "Abonnements", -7.07))
    candidats = [
        banques._candidat("a", date(2027, 12, 18), "CARTE LIDL", -23.4, "Compte courant", "banque"),   # déjà saisi 2 jours avant
        banques._candidat("b", date(2027, 12, 20), "CARTE LIDL", -23.4, "Compte courant", "banque"),   # 2e achat : nouveau
        banques._candidat("c", date(2027, 12, 19), "PRLV SEPA SPOTIFY", -7.07, "Compte courant", "banque"),
        banques._candidat("d", date(2026, 12, 30), "Vieux", -1.0, "Compte courant", "banque"),
    ]
    etat = banques.charger("/dossier/absent")
    assert banques.trier(candidats, etat, ops_plan, 2027) == (2, 1, 1)
    assert [(a["cle"], a["categorie"]) for a in etat["a_valider"]] == [("c", "Abonnements"), ("b", "Courses")]
    assert banques.trier(candidats, etat, ops_plan, 2027) == (0, 0, 1)  # rien n'est proposé deux fois
