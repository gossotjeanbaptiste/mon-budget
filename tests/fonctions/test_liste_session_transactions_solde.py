from datetime import date

from tresora import banques


def test_liste_session_transactions_solde(monkeypatch):
    rep = {"/aspsps": {"aspsps": [{"name": "CIC", "maximum_consent_validity": 7776000}, {"name": "Sans durée"}]},
           "/sessions": {"aspsp": {"name": "CIC"}, "access": {"valid_until": "2026-06-01"},
                         "accounts": [{"uid": "u1", "name": "CC", "account_id": {"iban": "FR761234"}}, {"uid": "u2", "product": "Livret"}]},
           "/accounts/u1/balances": {"balances": [{"balance_type": "XPCD", "balance_amount": {"amount": "1"}},
                                                  {"balance_type": "CLAV", "balance_amount": {"amount": "12.345"}}]}}
    pages = [{"transactions": [1], "continuation_key": "k"}, {"transactions": [2]}]
    vus = []

    def appel(methode, chemin, app_id, cle, corps=None, params=None):
        if chemin.endswith("/transactions"):
            vus.append(params)
            return pages[len(vus) - 1]
        return rep[chemin]
    monkeypatch.setattr(banques, "appel", appel)
    assert banques.liste_banques("a", "c") == {"CIC": 7776000, "Sans durée": int(banques.ACCES_MAX.total_seconds())}
    s = banques.ouvrir_session("a", "c", "code")
    assert s["u1"]["fin"] == "1234" and s["u1"]["banque"] == "CIC" and s["u2"]["nom"] == "Livret" and s["u2"]["fin"] == ""
    assert banques.transactions("a", "c", "u1", date(2026, 1, 1)) == [1, 2]
    assert vus == [{"date_from": "2026-01-01"}, {"date_from": "2026-01-01", "continuation_key": "k"}]
    assert banques.solde("a", "c", "u1") == 12.35  # le solde comptable disponible passe en premier
    monkeypatch.setattr(banques, "appel", lambda *a, **k: {"balances": []})
    assert banques.solde("a", "c", "u1") is None
