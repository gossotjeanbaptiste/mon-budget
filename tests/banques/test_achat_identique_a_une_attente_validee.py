from datetime import date

from tresora import banques
from aides import ops_du_plan


def test_achat_identique_a_une_attente_validee():
    """Une attente passée en débitée à la main est déjà dans le plan : quand la banque la débite, l'achat identique d'après reste proposé."""
    jour = date.today()
    a, b = (banques._candidat(k, jour, "CAFE", -2.1, "Compte courant", "banque") for k in "ab")
    etat = banques.charger("/dossier/absent")
    etat["attente_validee"].append(a | {"cle": "p", "venait_attente": True})
    candidats, *_ = banques.suivre_attente(etat, [a, b], {"Compte courant"})
    assert banques.trier(candidats, etat, ops_du_plan((jour, "Café", "", -2.1)), jour.year) == (1, 0, 0)
