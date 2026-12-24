import re

from tresora import banques


def lire_ofx(contenu, compte):
    texte = banques._texte(contenu)
    out, deja = [], {}
    for bloc in re.findall(r"<STMTTRN>(.*?)(?:</STMTTRN>|(?=<STMTTRN>)|</BANKTRANLIST>)", texte, re.S | re.I):
        d, m = banques._date(banques._champ_ofx(bloc, "DTPOSTED")[:8]), banques._montant(banques._champ_ofx(bloc, "TRNAMT"))
        if not d or m is None:
            continue
        libelle = " ".join(x for x in (banques._champ_ofx(bloc, "NAME"), banques._champ_ofx(bloc, "MEMO")) if x)
        ref = banques._champ_ofx(bloc, "FITID")
        cle = banques._cle("ofx", compte, ref or (d, m, libelle))
        out.append(banques._candidat(cle if ref else banques._cle_unique(cle, deja), d, libelle, m, compte, "relevé"))
    if not out:
        raise banques.ErreurBanque("Aucune opération trouvée dans ce fichier OFX.")
    return out
