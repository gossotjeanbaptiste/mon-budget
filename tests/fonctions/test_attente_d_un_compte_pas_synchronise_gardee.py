from tresora import banques


def test_attente_d_un_compte_pas_synchronise_gardee():
    etat = banques.charger("/absent")
    etat["attente_debit"] = [{"cle": "p", "compte": "Livret A", "montant": -1.0, "date": "2026-01-01"}]
    banques.suivre_attente(etat, [], {"Compte courant"})
    assert etat["attente_debit"][0]["cle"] == "p" and not etat["attente_debit"][0].get("disparue")
