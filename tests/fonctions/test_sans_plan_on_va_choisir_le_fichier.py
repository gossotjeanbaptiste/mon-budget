import tresora.app as appli


def test_sans_plan_on_va_choisir_le_fichier(client):
    appli.ecrire_config(fichier="")
    for url in ("/", "/operations", "/banques"):
        rep = client.get(url)
        assert rep.status_code == 302 and rep.headers["Location"].endswith("/fichier"), url
    assert client.get("/fichier").status_code == 200
    assert client.get("/fichier/telecharger").status_code == 404
