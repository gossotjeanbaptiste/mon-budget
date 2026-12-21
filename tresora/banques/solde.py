from tresora import banques


def solde(app_id, cle, uid):
    soldes = banques.appel("GET", f"/accounts/{uid}/balances", app_id, cle).get("balances", [])
    prefere = ("CLAV", "ITAV", "CLBD", "XPCD")
    soldes.sort(key=lambda b: prefere.index(b.get("balance_type")) if b.get("balance_type") in prefere else len(prefere))
    return round(float(soldes[0]["balance_amount"]["amount"]), 2) if soldes else None
