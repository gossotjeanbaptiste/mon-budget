import tresora.app as appli


def retour_banque():
    # Enable Banking n'accepte que https : la banque renvoie vers une page qui ne s'ouvre pas, dont on colle l'adresse ici.
    return f"https://127.0.0.1:{appli.PORT}/banques/retour"
