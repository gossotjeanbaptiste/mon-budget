from tresora import banques


def test_transaction_enable_banking():
    t = {"entry_reference": "E1", "transaction_amount": {"amount": "23.40", "currency": "EUR"}, "credit_debit_indicator": "DBIT",
         "status": "BOOK", "booking_date": "2027-12-18", "remittance_information": ["CARTE LIDL"]}
    o = banques.depuis_banque(t, "uid1", "Compte courant")
    assert (o["date"], o["montant"], o["libelle"], o["source"]) == ("2027-12-18", -23.4, "CARTE LIDL", "banque")
    attente = banques.depuis_banque(t | {"status": "PDNG", "transaction_date": "2027-12-16"}, "uid1", "Compte courant")
    assert attente["attente"] and attente["date"] == "2027-12-16" and attente["cle"] != o["cle"]  # pas encore débitée
    assert banques.depuis_banque(t | {"status": "RJCT"}, "uid1", "Compte courant") is None  # rejetée
    credit = banques.depuis_banque(t | {"credit_debit_indicator": "CRDT", "remittance_information": [], "debtor": {"name": "CAF"}},
                                   "uid1", "Compte courant")
    assert credit["montant"] == 23.4 and credit["libelle"] == "CAF"
