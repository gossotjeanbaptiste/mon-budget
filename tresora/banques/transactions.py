from tresora import banques


def transactions(app_id, cle, uid, depuis):
    out, suite = [], None
    for _ in range(50):  # garde-fou : 50 pages au plus
        params = {"date_from": depuis.isoformat()}
        if suite:
            params["continuation_key"] = suite
        rep = banques.appel("GET", f"/accounts/{uid}/transactions", app_id, cle, params=params)
        out += rep.get("transactions", [])
        suite = rep.get("continuation_key")
        if not suite:
            break
    return out
