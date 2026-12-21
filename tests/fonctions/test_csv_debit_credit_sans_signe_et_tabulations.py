from tresora import banques


def test_csv_debit_credit_sans_signe_et_tabulations():
    contenu = "Date\tDescription\tDébit\tCrédit\n01/02/2026\tACHAT\t-4,00\t\n02/02/2026\tREMB\t\t6,00\n03/02/2026\tZERO\t0\t\n" \
              "court\n".encode()
    assert [(o["libelle"], o["montant"]) for o in banques.lire_csv(contenu, "Livret A")] == [("ACHAT", -4.0), ("REMB", 6.0)]
