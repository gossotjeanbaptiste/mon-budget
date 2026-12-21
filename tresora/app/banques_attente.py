import tresora.app as appli


@appli.app.post("/banques/attente")
def banques_attente():
    """Opérations en attente : « débitée » les passe à valider, « supprimer » les oublie (paiement temporaire)."""
    return appli.action_banque(appli._banques_attente)
