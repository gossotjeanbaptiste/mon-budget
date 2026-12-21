import pytest

from tresora import banques


def test_csv_montant_signe_et_virgule():
    contenu = b'date,label,amount\n2027-03-01,"Salaire, mars","+1,250.00"\n2027-03-02,Boulangerie,-3.20\n'
    assert [o["montant"] for o in banques.lire_csv(contenu, "Compte courant")] == [1250.0, -3.2]
    with pytest.raises(banques.ErreurBanque, match="colonnes"):
        banques.lire_csv(b"a;b;c\n1;2;3\n", "Compte courant")
