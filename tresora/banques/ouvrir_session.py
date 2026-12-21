from tresora import banques


def ouvrir_session(app_id, cle, code):
    rep = banques.appel("POST", "/sessions", app_id, cle, corps={"code": code})
    comptes = {}
    for a in rep.get("accounts", []):
        iban = (a.get("account_id") or {}).get("iban") or ""
        comptes[a["uid"]] = {"nom": a.get("name") or a.get("product") or "Compte", "fin": iban[-4:],
                             "banque": (rep.get("aspsp") or {}).get("name", ""), "jusqua": (rep.get("access") or {}).get("valid_until", ""),
                             "plan": "", "solde": None, "depuis": ""}
    return comptes
