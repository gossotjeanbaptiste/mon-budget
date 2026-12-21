import tresora.app as appli


@appli.app.after_request
def entetes_securite(reponse):
    """Pas d'affichage dans le cadre d'un autre site, pas de devinette de type, rien de la page dans le cache du navigateur."""
    reponse.headers["X-Frame-Options"] = "DENY"
    reponse.headers["Content-Security-Policy"] = "frame-ancestors 'none'; base-uri 'none'; object-src 'none'"
    reponse.headers["X-Content-Type-Options"] = "nosniff"
    reponse.headers["Referrer-Policy"] = "no-referrer"  # l'adresse de retour de la banque (code d'accès) ne fuit pas
    if reponse.mimetype in ("text/html", "application/json") or "attachment" in reponse.headers.get("Content-Disposition", ""):
        reponse.headers["Cache-Control"] = "no-store"  # soldes, opérations, plan téléchargé : jamais gardés en cache
    return reponse
