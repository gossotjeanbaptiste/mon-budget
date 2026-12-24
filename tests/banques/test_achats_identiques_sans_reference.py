from tresora import banques
import tresora.app as appli
from aides import etat_avec_compte


def test_achats_identiques_sans_reference(plan, client, monkeypatch):
    """Sans référence de la banque, deux cafés le même jour restent deux opérations, et ne reviennent pas à la synchro suivante."""
    etat_avec_compte()
    t = {"status": "BOOK", "booking_date": "2026-03-01", "transaction_amount": {"amount": "-2.1"}, "remittance_information": ["CAFE"]}
    monkeypatch.setattr(banques, "transactions", lambda *a: [t, dict(t)])
    monkeypatch.setattr(banques, "solde", lambda *a: 1.0)
    for _ in range(2):
        client.post("/banques/synchroniser", data={"csrf": client.jeton})
        assert len(banques.charger(appli.BANQUES)["a_valider"]) == 2

    bloc = "<STMTTRN><DTPOSTED>20260301<TRNAMT>-2.10<NAME>CAFE</STMTTRN>"
    assert len({c["cle"] for c in banques.lire_ofx(f"<OFX>{bloc * 2}</BANKTRANLIST>".encode(), "Livret A")}) == 2
    bloc = bloc.replace("<NAME>", "<FITID>r1<NAME>")  # même référence : la même opération
    assert len({c["cle"] for c in banques.lire_ofx(f"<OFX>{bloc * 2}</BANKTRANLIST>".encode(), "Livret A")}) == 1
