from tresora import banques


def test_depuis_banque_sans_date():
    assert banques.depuis_banque({"status": "BOOK", "transaction_amount": {"amount": "1"}}, "u", "Livret A") is None
    t = {"status": "BOOK", "booking_date": "2026-01-02", "transaction_amount": {"amount": "-3"}}
    assert banques.depuis_banque(t, "u", "Livret A")["montant"] == -3.0  # signe dans le montant, sans indicateur
