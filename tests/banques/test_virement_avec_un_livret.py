from datetime import date

from tresora import banques


def test_virement_avec_un_livret():
    assert banques.deviner_livret("VIR LIVRET JEUNE M DUPONT", "Compte courant") == "virement:Livret jeune"
    assert banques.deviner_livret("VIR Livret A", "Compte courant") == "virement:Livret A"
    assert banques.deviner_livret("VIR DE M DUPONT SPOTIFY", "Compte courant") == ""
    assert banques.deviner_livret("VIR LIVRET A", "Livret A") == ""  # pas de virement d'un compte vers lui-même
    etat = banques.charger("/dossier/absent")
    banques.trier([banques._candidat("v", date(2027, 3, 1), "VIR LIVRET JEUNE", 40.0, "Compte courant", "banque")], etat, [], 2027)
    assert etat["a_valider"][0]["categorie"] == "virement:Livret jeune"
