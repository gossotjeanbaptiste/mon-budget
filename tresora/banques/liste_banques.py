from tresora import banques


def liste_banques(app_id, cle, pays="FR"):
    """{nom: durée d'accès max en secondes} des banques du pays qui donnent accès aux comptes."""
    rep = banques.appel("GET", "/aspsps", app_id, cle, params={"country": pays, "service": "AIS", "psu_type": "personal"})
    return {a["name"]: int(a.get("maximum_consent_validity") or banques.ACCES_MAX.total_seconds()) for a in rep.get("aspsps", [])}
