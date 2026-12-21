from datetime import date
import html

from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli


def test_banques_valider_virement_livret(f27, tmp_path, monkeypatch):
    from tresora import banques
    monkeypatch.setattr(appli, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr(appli, "SAUVEGARDES", tmp_path / "sauv")
    monkeypatch.setattr(appli, "BANQUES", tmp_path / "banques")
    appli.choisir_fichier(f27)
    avant = classeur.resume(Classeur(f27))
    etat = banques.charger(appli.BANQUES)
    banques.trier([banques._candidat("v1", date(2027, 3, 1), "VIR LIVRET JEUNE", 40.0, "Compte courant", "banque"),
                   banques._candidat("d1", date(2027, 3, 2), "CARTE LIDL", -12.5, "Compte courant", "banque")],
                  etat, classeur.operations(Classeur(f27)), 2027)
    banques.enregistrer(appli.BANQUES, etat)
    cl = appli.app.test_client()
    assert "↔ Virement avec Livret jeune" in cl.get("/banques").get_data(as_text=True)
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    rep = cl.post("/banques/valider", data={"csrf": jeton, "action": "ajouter", "choix": ["v1", "d1"],
                                            "categorie_v1": "virement:Livret jeune", "categorie_d1": ""}, follow_redirects=True)
    assert "2 opérations ajoutées" in html.unescape(rep.get_data(as_text=True))
    c = Classeur(f27)
    r = classeur.resume(c)
    legs = [o for o in classeur.operations(c) if o["virement"] and o["date"] == date(2027, 3, 1)]
    assert sorted((o["compte"], o["montant"]) for o in legs) == [("Compte courant", 40.0), ("Livret jeune", -40.0)]
    assert round(r["total"] - avant["total"], 2) == -12.5  # le virement ne change pas le total, la dépense si
    assert banques.charger(appli.BANQUES)["a_valider"] == []
