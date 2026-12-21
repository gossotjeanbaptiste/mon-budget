from datetime import date

from tresora import banques
import tresora.app as appli
from aides import texte


def test_attente_debitee_ou_supprimee(plan, client):
    etat = banques.charger(appli.BANQUES)
    p = lambda cle, lib: banques._candidat(cle, date(2026, 3, 1), lib, -9.0, "Compte courant", "banque") | {"attente": True}  # noqa: E731
    etat["attente_debit"] = [p("p1", "CARTE LIDL"), p("p2", "CAUTION")]
    banques.enregistrer(appli.BANQUES, etat)
    assert "Coche au moins" in texte(client.post("/banques/attente", data={"csrf": client.jeton}, follow_redirects=True))
    rep = client.post("/banques/attente", data={"csrf": client.jeton, "attente": "p1", "action": "debitee"}, follow_redirects=True)
    assert "1 opération passée en débitée" in texte(rep)
    rep = client.post("/banques/attente", data={"csrf": client.jeton, "attente": "p2", "action": "supprimer"}, follow_redirects=True)
    assert "1 opération en attente supprimée" in texte(rep)
    etat = banques.charger(appli.BANQUES)
    assert etat["attente_debit"] == [] and {"p1", "p2"} <= set(etat["vus"])
    a = etat["a_valider"][0]
    assert a["cle"] == "p1" and a["venait_attente"] and a["categorie"] == "Courses" and "attente" not in a
