import pytest

import tresora.app as appli
from aides import connecter, horloge
from tresora import classeur
from tresora.classeur import Classeur


@pytest.mark.sans_connexion_auto
def test_rien_ecrit_apres_le_verrouillage(plan, client, monkeypatch):
    h = horloge(monkeypatch)
    connecter(client, h)
    h[0] += 16 * 60
    rep = client.post("/operations", data={"csrf": client.jeton, "date": "2026-03-01", "libelle": "Trop tard", "montant": "1",
                                           "compte": "Compte courant", "sens": "depense"})
    assert rep.headers["Location"].endswith("/connexion")
    assert "Trop tard" not in [o["libelle"] for o in classeur.operations(Classeur(plan))]
    assert not appli.VERROU_ECRITURE.locked()
