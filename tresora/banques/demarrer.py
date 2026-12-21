from datetime import datetime
from datetime import timedelta
from datetime import timezone

from tresora import banques


def demarrer(app_id, cle, banque, pays, etat_aleatoire, retour, duree_max):
    jusqua = datetime.now(timezone.utc) + min(banques.ACCES_MAX, timedelta(seconds=duree_max)) - timedelta(minutes=5)
    rep = banques.appel("POST", "/auth", app_id, cle, corps={
        "access": {"valid_until": jusqua.isoformat()}, "aspsp": {"name": banque, "country": pays},
        "state": etat_aleatoire, "redirect_url": retour, "psu_type": "personal", "language": "fr"})
    if not str(rep.get("url", "")).startswith("https://"):  # l'appli redirige vers cette adresse : jamais autre chose qu'une page https
        raise banques.ErreurBanque("Enable Banking n'a pas renvoyé de page de connexion.")
    return rep["url"]
