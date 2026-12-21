from datetime import timedelta

from tresora import banques


def test_demarrer_duree_d_acces(monkeypatch):
    vu = {}
    monkeypatch.setattr(banques, "appel", lambda m, ch, a, c, corps=None: vu.update(corps) or {"url": "https://b/x"})
    banques.demarrer("a", "c", "CIC", "FR", "etat", "https://127.0.0.1:8765/banques/retour", 3600)
    from datetime import datetime, timezone
    jusqua = datetime.fromisoformat(vu["access"]["valid_until"])
    assert jusqua - datetime.now(timezone.utc) < timedelta(hours=1)  # jamais plus que ce que la banque permet
    assert vu["state"] == "etat" and vu["aspsp"] == {"name": "CIC", "country": "FR"}
