from tresora import banques


def lire_releve(nom, contenu, compte):
    if len(contenu) > 5 * 1024 * 1024:
        raise banques.ErreurBanque("Ce relevé est trop gros (5 Mo au plus).")
    return banques.lire_ofx(contenu, compte) if nom.lower().endswith((".ofx", ".qfx")) or b"<OFX>" in contenu[:2000].upper() \
        else banques.lire_csv(contenu, compte)
