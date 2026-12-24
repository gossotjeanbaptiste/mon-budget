from datetime import date

from tresora import banques


def test_operations_en_attente():
    def cand(cle, jour, montant, attente=False):
        o = banques._candidat(cle, date(2027, 3, jour), "CARTE HOTEL", montant, "Compte courant", "banque")
        return o | {"attente": True} if attente else o
    etat = banques.charger("/dossier/absent")
    # 1re synchro : deux en attente (une caution, un achat), rien d'écrit
    passees, nouvelles, debitees, disparues = banques.suivre_attente(
        etat, [cand("p1", 1, -150.0, True), cand("p2", 2, -30.0, True)], {"Compte courant"})
    assert (passees, nouvelles, debitees, disparues) == ([], 2, 0, 0) and len(etat["attente_debit"]) == 2
    # 2e synchro : l'achat est débité 2 jours après, la caution n'est plus renvoyée par la banque
    passees, nouvelles, debitees, disparues = banques.suivre_attente(etat, [cand("b2", 4, -30.0)], {"Compte courant"})
    assert [b["cle"] for b in passees] == ["b2"] and (nouvelles, debitees, disparues) == (0, 1, 1)
    assert [(p["cle"], p.get("disparue")) for p in etat["attente_debit"]] == [("p1", True)]
    # passée en débitée à la main puis ajoutée au plan : sa version débitée n'est pas reproposée
    etat["attente_validee"].append({"cle": "p3", "date": date.today().isoformat(), "compte": "Compte courant",
                                    "montant": -9.0, "venait_attente": True})
    jour = date.today()
    debit = banques._candidat("b3", jour, "CARTE CAFE", -9.0, "Compte courant", "banque")
    passees, *_ = banques.suivre_attente(etat, [debit], {"Compte courant"})
    assert "b3" in etat["vus"] and banques.trier(passees, etat, [], jour.year) == (0, 0, 0)
