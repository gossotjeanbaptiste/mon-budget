from tresora import banques


def test_debite():
    p = {"compte": "A", "montant": -5.0, "date": "2026-01-01"}
    assert banques._debite(p, p | {"date": "2026-01-11"}) and not banques._debite(p, p | {"date": "2026-01-12"})
    assert not banques._debite(p, p | {"date": "2025-12-31"}) and not banques._debite(p, p | {"montant": -5.01})
