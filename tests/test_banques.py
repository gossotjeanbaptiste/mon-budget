"""Tests de la partie Banques, sans internet ni plan Excel : python -m pytest tests/test_banques.py"""
from datetime import date

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from tresora import banques


def plan(*ops):
    return [{"ligne": i + 10, "date": d, "compte": "Compte courant", "libelle": lib, "categorie": cat, "montant": m}
            for i, (d, lib, cat, m) in enumerate(ops)]


def test_csv_banque_francaise():
    contenu = ("Relevé du compte\n\nDate opération;Libellé;Débit;Crédit\n"
               "18/12/2027;CARTE X4821 LIDL 17/12;23,40;\n"
               "19/12/2027;PRLV SEPA SPOTIFY;7,07;\n"
               "20/12/2027;VIR LIVRET A;;50,00\n"
               "20/12/2027;CARTE X4821 LIDL 17/12;23,40;\n"
               "Solde au 20/12/2027;;;1 234,56\n").encode("cp1252")
    ops = banques.lire_csv(contenu, "Compte courant")
    assert [(o["date"], o["montant"]) for o in ops] == [("2027-12-18", -23.4), ("2027-12-19", -7.07), ("2027-12-20", 50.0),
                                                       ("2027-12-20", -23.4)]
    assert ops[1]["libelle"] == "PRLV SEPA SPOTIFY" and ops[0]["source"] == "relevé"
    assert len({o["cle"] for o in ops}) == 4  # deux achats identiques n'ont pas la même clé
    assert [o["cle"] for o in banques.lire_csv(contenu, "Compte courant")] == [o["cle"] for o in ops]  # relire = mêmes clés


def test_csv_montant_signe_et_virgule():
    contenu = b'date,label,amount\n2027-03-01,"Salaire, mars","+1,250.00"\n2027-03-02,Boulangerie,-3.20\n'
    assert [o["montant"] for o in banques.lire_csv(contenu, "Compte courant")] == [1250.0, -3.2]
    with pytest.raises(banques.ErreurBanque, match="colonnes"):
        banques.lire_csv(b"a;b;c\n1;2;3\n", "Compte courant")


def test_ofx():
    contenu = b"""OFXHEADER:100\n<OFX><BANKTRANLIST>
<STMTTRN><TRNTYPE>DEBIT<DTPOSTED>20270105120000<TRNAMT>-12.50<FITID>A1<NAME>CARTE BOULANGERIE
<STMTTRN><TRNTYPE>CREDIT<DTPOSTED>20270106<TRNAMT>100,00<FITID>A2<NAME>VIR RECU<MEMO>Remboursement
</BANKTRANLIST></OFX>"""
    ops = banques.lire_releve("releve.ofx", contenu, "Livret A")
    assert [(o["date"], o["montant"], o["libelle"]) for o in ops] == [
        ("2027-01-05", -12.5, "CARTE BOULANGERIE"), ("2027-01-06", 100.0, "VIR RECU Remboursement")]


def test_transaction_enable_banking():
    t = {"entry_reference": "E1", "transaction_amount": {"amount": "23.40", "currency": "EUR"}, "credit_debit_indicator": "DBIT",
         "status": "BOOK", "booking_date": "2027-12-18", "remittance_information": ["CARTE LIDL"]}
    o = banques.depuis_banque(t, "uid1", "Compte courant")
    assert (o["date"], o["montant"], o["libelle"], o["source"]) == ("2027-12-18", -23.4, "CARTE LIDL", "banque")
    attente = banques.depuis_banque(t | {"status": "PDNG", "transaction_date": "2027-12-16"}, "uid1", "Compte courant")
    assert attente["attente"] and attente["date"] == "2027-12-16" and attente["cle"] != o["cle"]  # pas encore débitée
    assert banques.depuis_banque(t | {"status": "RJCT"}, "uid1", "Compte courant") is None  # rejetée
    credit = banques.depuis_banque(t | {"credit_debit_indicator": "CRDT", "remittance_information": [], "debtor": {"name": "CAF"}},
                                   "uid1", "Compte courant")
    assert credit["montant"] == 23.4 and credit["libelle"] == "CAF"


def test_trier_doublons_et_categorie():
    ops_plan = plan((date(2027, 12, 16), "Lidl", "Courses", -23.4), (date(2027, 11, 2), "Spotify premium", "Abonnements", -7.07))
    candidats = [
        banques._candidat("a", date(2027, 12, 18), "CARTE LIDL", -23.4, "Compte courant", "banque"),   # déjà saisi 2 jours avant
        banques._candidat("b", date(2027, 12, 20), "CARTE LIDL", -23.4, "Compte courant", "banque"),   # 2e achat : nouveau
        banques._candidat("c", date(2027, 12, 19), "PRLV SEPA SPOTIFY", -7.07, "Compte courant", "banque"),
        banques._candidat("d", date(2026, 12, 30), "Vieux", -1.0, "Compte courant", "banque"),
    ]
    etat = banques.charger("/dossier/absent")
    assert banques.trier(candidats, etat, ops_plan, 2027) == (2, 1, 1)
    assert [(a["cle"], a["categorie"]) for a in etat["a_valider"]] == [("c", "Abonnements"), ("b", "Courses")]
    assert banques.trier(candidats, etat, ops_plan, 2027) == (0, 0, 1)  # rien n'est proposé deux fois


def test_cle_et_jeton(tmp_path):
    cle = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    with pytest.raises(banques.ErreurBanque, match="8 caractères"):
        banques.chiffrer_cle(pem, "court")
    with pytest.raises(banques.ErreurBanque):
        banques.chiffrer_cle(b"pas une cle", "motdepasse")
    (tmp_path / "cle.pem").write_bytes(banques.chiffrer_cle(pem, "motdepasse"))
    assert b"ENCRYPTED" in (tmp_path / "cle.pem").read_bytes() and pem not in (tmp_path / "cle.pem").read_bytes()
    with pytest.raises(banques.ErreurBanque, match="incorrect"):
        banques.ouvrir_cle(tmp_path, "mauvais")
    texte = banques.ouvrir_cle(tmp_path, "motdepasse")
    j = banques.jeton("app-123", texte)
    assert jwt.get_unverified_header(j)["kid"] == "app-123"
    claims = jwt.decode(j, cle.public_key(), algorithms=["RS256"], audience="api.enablebanking.com")
    assert claims["iss"] == "enablebanking.com" and claims["exp"] - claims["iat"] <= 86400
    # une clé déjà chiffrée avec le même mot de passe est acceptée telle quelle
    assert banques.chiffrer_cle((tmp_path / "cle.pem").read_bytes(), "motdepasse")
    banques.enregistrer(tmp_path, {"app_id": "x"})
    assert banques.charger(tmp_path)["app_id"] == "x" and banques.charger(tmp_path)["a_valider"] == []


def test_virement_avec_un_livret():
    assert banques.deviner_livret("VIR LIVRET JEUNE M DUPONT", "Compte courant") == "virement:Livret jeune"
    assert banques.deviner_livret("VIR Livret A", "Compte courant") == "virement:Livret A"
    assert banques.deviner_livret("VIR DE M DUPONT SPOTIFY", "Compte courant") == ""
    assert banques.deviner_livret("VIR LIVRET A", "Livret A") == ""  # pas de virement d'un compte vers lui-même
    etat = banques.charger("/dossier/absent")
    banques.trier([banques._candidat("v", date(2027, 3, 1), "VIR LIVRET JEUNE", 40.0, "Compte courant", "banque")], etat, [], 2027)
    assert etat["a_valider"][0]["categorie"] == "virement:Livret jeune"


def test_operations_en_attente():
    def cand(cle, jour, montant, attente=False):
        o = banques._candidat(cle, date(2027, 3, jour), "CARTE HOTEL", montant, "Compte courant", "banque")
        return o | {"attente": True} if attente else o
    etat = banques.charger("/dossier/absent")
    # 1re synchro : deux en attente (une caution, un achat), rien d'écrit
    passees, nouvelles, debitees, disparues = banques.suivre_attente(
        etat, [cand("p1", 1, -150.0, True), cand("p2", 2, -30.0, True)], {"Compte courant"})
    assert (passees, nouvelles, debitees, disparues) == ([], 2, 0, 0) and len(etat["attente_debit"]) == 2
    # 2e synchro : l'achat est débité 2 jours après, la caution n'est plus renvoyée par la banque
    passees, nouvelles, debitees, disparues = banques.suivre_attente(etat, [cand("b2", 4, -30.0)], {"Compte courant"})
    assert [b["cle"] for b in passees] == ["b2"] and (nouvelles, debitees, disparues) == (0, 1, 1)
    assert [(p["cle"], p.get("disparue")) for p in etat["attente_debit"]] == [("p1", True)]
    # passée en débitée à la main puis ajoutée au plan : sa version débitée n'est pas reproposée
    etat["attente_validee"].append({"cle": "p3", "date": date.today().isoformat(), "compte": "Compte courant",
                                    "montant": -9.0, "venait_attente": True})
    jour = date.today()
    debit = banques._candidat("b3", jour, "CARTE CAFE", -9.0, "Compte courant", "banque")
    passees, *_ = banques.suivre_attente(etat, [debit], {"Compte courant"})
    assert passees == [] and "b3" in etat["vus"]
