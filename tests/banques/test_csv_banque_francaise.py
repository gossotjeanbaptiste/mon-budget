from tresora import banques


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
