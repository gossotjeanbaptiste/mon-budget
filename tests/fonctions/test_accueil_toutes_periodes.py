import tresora.app as appli
from aides import texte


def test_accueil_toutes_periodes(plan, client):
    for p in list(appli.PERIODES) + ["inconnue"]:
        page = texte(client.get(f"/?p={p}"))
        assert "1 763,51 €" in page, p
