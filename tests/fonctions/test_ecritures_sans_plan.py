import tresora.app as appli


def test_ecritures_sans_plan(client):
    appli.ecrire_config(fichier="")
    for url, data in (("/operations", {}), ("/virements", {}), ("/operations/2", {})):
        assert client.post(url, data={"csrf": client.jeton} | data).headers["Location"].endswith("/fichier"), url
