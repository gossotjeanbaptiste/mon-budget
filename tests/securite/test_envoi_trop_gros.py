import io

import tresora.app as appli


def test_envoi_trop_gros(plan, client):
    gros = io.BytesIO(b"0" * (appli.app.config["MAX_CONTENT_LENGTH"] + 1))
    assert client.post("/fichier", data={"csrf": client.jeton, "envoi": (gros, "x.xlsx")}).status_code == 413
