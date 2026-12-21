import html

from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli


def test_virement_entre_mes_comptes(f27, tmp_path, monkeypatch):
    avant = classeur.resume(Classeur(f27))
    monkeypatch.setattr(appli, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr(appli, "SAUVEGARDES", tmp_path / "sauv")
    appli.choisir_fichier(f27)
    cl = appli.app.test_client()
    cl.get("/operations")
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    form = {"csrf": jeton, "date": "2027-02-03", "montant": "50", "de": "Livret jeune", "vers": "Compte courant"}
    assert "doivent être différents" in html.unescape(cl.post("/virements", data=form | {"vers": "Livret jeune"},
                                                             follow_redirects=True).get_data(as_text=True))
    assert "Virement ajouté" in html.unescape(cl.post("/virements", data=form, follow_redirects=True).get_data(as_text=True))
    c = Classeur(f27)
    r = classeur.resume(c)
    legs = [o for o in classeur.operations(c) if o["virement"]]
    # 2 lignes, ni dépense ni rentrée ni maman ; les totaux ne bougent pas, les comptes si
    assert sorted(o["montant"] for o in legs) == [-50, 50] and not any(o["maman"] for o in legs)
    assert (r["moi"], r["total"], r["maman"], r["mois"]) == (avant["moi"], avant["total"], avant["maman"], avant["mois"])
    assert r["evolution"][-1][3] - avant["evolution"][-1][3] == 50 and r["evolution"][-1][4] - avant["evolution"][-1][4] == -50
    assert c.ws.cell(legs[0]["ligne"], c.col["À exclure ?"]).value == "Oui"
    # supprimer une ligne supprime les deux
    o = legs[0]
    rep = cl.post(f"/operations/{o['ligne']}", data={"csrf": jeton, "action": "supprimer", "empreinte": appli.empreinte(o)},
                  follow_redirects=True)
    assert "l'autre ligne du virement" in html.unescape(rep.get_data(as_text=True))
    assert not any(o["virement"] for o in classeur.operations(Classeur(f27)))
