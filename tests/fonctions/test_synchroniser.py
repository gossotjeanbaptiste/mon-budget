from datetime import date
from datetime import timedelta

from tresora import banques
import tresora.app as appli
from aides import etat_avec_compte, texte


def test_synchroniser(plan, client, monkeypatch):
    etat_avec_compte()
    t = lambda ref, jour, m, statut="BOOK", lib="CARTE": {"entry_reference": ref, "status": statut,  # noqa: E731
                                                          "booking_date": f"2026-03-{jour:02d}", "transaction_date": f"2026-03-{jour:02d}",
                                                          "transaction_amount": {"amount": str(m)}, "remittance_information": [lib]}
    appels = []

    def transactions(app_id, cle, uid, depuis):
        appels.append(depuis)
        if len(appels) == 1:
            raise banques.PeriodeRefusee("trop loin")  # la banque refuse l'année entière : on réessaie sur 89 jours
        return [t("a", 1, "-12.5", lib="CARTE LIDL"), t("b", 2, "-9", "PDNG"), t("c", 3, "-1", "RJCT"),
                t("d", 6, "-45.5", lib="Lidl")]  # « d » : déjà dans le plan (6 janvier ? non : 6 mars, autre date)
    monkeypatch.setattr(banques, "transactions", transactions)
    monkeypatch.setattr(banques, "solde", lambda *a: 432.1)
    rep = texte(client.post("/banques/synchroniser", data={"csrf": client.jeton}, follow_redirects=True))
    assert "Synchro faite : 2 nouvelles à valider, 0 déjà dans le plan, 1 en attente de débit" in rep
    assert appels[0] == date(2026, 1, 1) and appels[1] == max(date(2026, 1, 1), date.today() - timedelta(days=89))
    etat = banques.charger(appli.BANQUES)
    cpt = etat["comptes"]["u1"]
    assert cpt["solde"] == 432.1 and cpt["reprises"] == {"2026": (date.today() - timedelta(days=10)).isoformat()}
    assert [h["libelle"] for h in cpt["historique"]] == ["CARTE LIDL", "Lidl"]
    assert [a["categorie"] for a in etat["a_valider"]] == ["Courses", "Courses"]  # devinée d'après « Lidl » dans le plan
    assert len(etat["attente_debit"]) == 1
