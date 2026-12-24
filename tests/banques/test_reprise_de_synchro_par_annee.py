from datetime import date

from tresora import banques
import tresora.app as appli
from aides import etat_avec_compte, plan_essai


def test_reprise_de_synchro_par_annee(plan, client, tmp_path, monkeypatch):
    """Synchroniser le plan 2027 ne fait pas sauter la fin de 2026 ; l'ancienne date unique (« depuis ») est reprise."""
    etat_avec_compte(depuis="2026-03-01")
    debuts = []
    monkeypatch.setattr(banques, "transactions", lambda *a: debuts.append(a[3]) or [])
    monkeypatch.setattr(banques, "solde", lambda *a: None)
    appli.choisir_fichier(plan_essai(tmp_path / "2027.xlsx", annee=2027))
    client.post("/banques/synchroniser", data={"csrf": client.jeton})
    appli.choisir_fichier(plan)
    client.post("/banques/synchroniser", data={"csrf": client.jeton})
    assert debuts == [date(2027, 1, 1), date(2026, 3, 1)]
