import re

from tresora import banques


def lire_ofx(contenu, compte):
    texte = banques._texte(contenu)
    out = []
    for bloc in re.findall(r"<STMTTRN>(.*?)(?:</STMTTRN>|(?=<STMTTRN>)|</BANKTRANLIST>)", texte, re.S | re.I):
        champ = lambda nom: (re.search(rf"<{nom}>([^<\r\n]*)", bloc, re.I) or [None, ""])[1].strip()  # noqa: E731
        d, m = banques._date(champ("DTPOSTED")[:8]), banques._montant(champ("TRNAMT"))
        if not d or m is None:
            continue
        libelle = " ".join(x for x in (champ("NAME"), champ("MEMO")) if x)
        out.append(banques._candidat(banques._cle("ofx", compte, champ("FITID") or (d, m, libelle)), d, libelle, m, compte, "relevé"))
    if not out:
        raise banques.ErreurBanque("Aucune opération trouvée dans ce fichier OFX.")
    return out
