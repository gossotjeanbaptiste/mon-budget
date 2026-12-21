import pytest

import tresora.app as appli


@pytest.mark.sans_connexion_auto
def test_toutes_les_pages_demandent_la_connexion(plan):
    cl = appli.app.test_client()
    for regle in appli.app.url_map.iter_rules():
        if regle.endpoint in ("connexion", "static"):
            continue
        url = regle.rule.replace("<int:ligne>", "2").replace("<uid>", "x")
        for methode in sorted(regle.methods - {"HEAD", "OPTIONS"}):
            cl.get("/connexion")
            with cl.session_transaction() as s:
                jeton = s["csrf"]
            rep = cl.open(url, method=methode, data={"csrf": jeton})
            assert rep.status_code == 302 and rep.headers["Location"].endswith("/connexion"), (methode, url)
