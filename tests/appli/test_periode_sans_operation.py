from datetime import date

import tresora.app as appli


def test_periode_sans_operation():
    plat = [(date(2027, 1, 1), 50.0, 80.0, 10.0, 60.0, 10.0)]  # aucune opération : échelle plate
    s = appli.courbe(plat, 2027, periode="1m")
    assert s["variations"] == [0, 0] and s["lignes"]
    assert appli.repartition([-3.0, 90.0, 10.0], ["a", "b", "c"])["parts"][0]["pct"] == 0
