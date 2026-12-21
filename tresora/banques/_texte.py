from tresora import banques


def _texte(contenu):
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return contenu.decode(enc)
        except UnicodeDecodeError:
            pass
    raise banques.ErreurBanque("Le relevé n'est pas un fichier texte lisible.")
