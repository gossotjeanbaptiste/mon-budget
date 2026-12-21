from tresora import banques


def test_trier_garde_5000_vus_au_plus():
    etat = banques.charger("/absent")
    etat["vus"] = [str(i) for i in range(6000)]
    banques.trier([], etat, [], 2026)
    assert len(etat["vus"]) == 5000 and etat["vus"][-1] == "5999"
