import pytest

from tresora import classeur
from tresora.classeur import Classeur


@pytest.mark.parametrize("jeton", [None, "", "faux", "0" * 32])
def test_formulaire_sans_bon_jeton_refuse(plan, client, jeton):
    data = {"date": "2026-03-01", "libelle": "Pirate", "montant": "1", "compte": "Compte courant", "sens": "depense"}
    if jeton is not None:
        data["csrf"] = jeton
    assert client.post("/operations", data=data).status_code == 400
    assert "Pirate" not in [o["libelle"] for o in classeur.operations(Classeur(plan))]
