import tresora.app as appli


def test_toutes_les_routes_post_refusent_sans_jeton(plan, client):
    for regle in appli.app.url_map.iter_rules():
        if "POST" in regle.methods:
            url = regle.rule.replace("<int:ligne>", "2").replace("<uid>", "x")
            assert client.post(url).status_code == 400, url
