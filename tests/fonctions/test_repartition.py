import tresora.app as appli


def test_repartition():
    rep = appli.repartition([50.0, 150.0, 0.0], ["a", "b", "c"])
    assert [p["pct"] for p in rep["parts"]] == [25, 75, 0]
    assert appli.repartition([0.0, 0.0, 0.0], ["a", "b", "c"])["parts"][0]["pct"] == 0  # pas de division par zéro
