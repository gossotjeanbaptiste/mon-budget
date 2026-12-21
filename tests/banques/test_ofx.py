from tresora import banques


def test_ofx():
    contenu = b"""OFXHEADER:100\n<OFX><BANKTRANLIST>
<STMTTRN><TRNTYPE>DEBIT<DTPOSTED>20270105120000<TRNAMT>-12.50<FITID>A1<NAME>CARTE BOULANGERIE
<STMTTRN><TRNTYPE>CREDIT<DTPOSTED>20270106<TRNAMT>100,00<FITID>A2<NAME>VIR RECU<MEMO>Remboursement
</BANKTRANLIST></OFX>"""
    ops = banques.lire_releve("releve.ofx", contenu, "Livret A")
    assert [(o["date"], o["montant"], o["libelle"]) for o in ops] == [
        ("2027-01-05", -12.5, "CARTE BOULANGERIE"), ("2027-01-06", 100.0, "VIR RECU Remboursement")]
