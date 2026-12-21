import tresora.app as appli


def test_graduations():
    g = appli.graduations(100, 0, 300, lambda v: -v)
    assert [x["txt"] for x in g] == ["0 €", "100 €", "200 €", "300 €"] and g[-1]["y"] == -300
