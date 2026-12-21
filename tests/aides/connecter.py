from werkzeug.security import generate_password_hash

import tresora.app as appli


def connecter(client, horloge):
    """Vraie connexion par mot de passe, à l'heure horloge[0] (secondes)."""
    appli.ecrire_config(mot_de_passe=generate_password_hash("bonmotdepasse"))
    assert client.post("/connexion", data={"csrf": client.jeton, "mot_de_passe": "bonmotdepasse"}).status_code == 302
    client.get("/connexion")  # la session neuve reçoit son jeton à la page suivante
    with client.session_transaction() as s:
        client.jeton = s["csrf"]
