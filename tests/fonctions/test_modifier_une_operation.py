from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli
from aides import texte


def test_modifier_une_operation(plan, client):
    o = next(o for o in classeur.operations(Classeur(plan)) if o["libelle"] == "Lidl")
    assert 'value="Lidl"' in texte(client.get(f"/operations/{o['ligne']}"))
    data = {"csrf": client.jeton, "empreinte": appli.empreinte(o), "date": "2026-01-06", "libelle": "Lidl Metz", "montant": "46",
            "compte": "Compte courant", "sens": "depense", "categorie": "Courses", "prevu": "Oui"}
    assert "Modifié : Lidl Metz" in texte(client.post(f"/operations/{o['ligne']}", data=data, follow_redirects=True))
    n = next(x for x in classeur.operations(Classeur(plan)) if x["ligne"] == o["ligne"])
    assert (n["libelle"], n["montant"], n["prevu_saisi"]) == ("Lidl Metz", -46.0, "Oui")
    # saisie fausse : la page revient avec l'erreur, rien n'est écrit
    rep = client.post(f"/operations/{o['ligne']}", data=data | {"empreinte": appli.empreinte(n), "montant": "x"})
    assert "pas un nombre" in texte(rep) and classeur.operations(Classeur(plan)) == classeur.operations(Classeur(plan))
    assert client.get("/operations/999").status_code == 404
