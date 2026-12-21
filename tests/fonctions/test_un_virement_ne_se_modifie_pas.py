from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli
from aides import VIR, texte


def test_un_virement_ne_se_modifie_pas(plan, client):
    client.post("/virements", data={"csrf": client.jeton} | VIR)
    o = next(o for o in classeur.operations(Classeur(plan)) if o["virement"])
    rep = client.post(f"/operations/{o['ligne']}", data={"csrf": client.jeton, "empreinte": appli.empreinte(o), "date": "2026-04-01",
                                                         "libelle": "x", "montant": "1", "compte": "Compte courant"})
    assert "ne se modifie pas" in texte(rep)
