from tresora import banques


def _cle_unique(cle, deja):
    """Sans référence de la banque, deux achats identiques le même jour restent deux opérations ; deja compte les clés déjà données."""
    deja[cle] = deja.get(cle, 0) + 1
    return cle if deja[cle] == 1 else banques._cle(cle, deja[cle])
