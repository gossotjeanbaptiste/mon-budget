from datetime import date

from tresora import banques


def test_transactions_50_pages_au_plus(monkeypatch):
    monkeypatch.setattr(banques, "appel", lambda *a, **k: {"transactions": [0], "continuation_key": "toujours"})
    assert len(banques.transactions("a", "c", "u", date(2026, 1, 1))) == 50
