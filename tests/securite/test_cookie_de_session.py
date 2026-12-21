import tresora.app as appli


def test_cookie_de_session():
    cl = appli.app.test_client()
    cookie = cl.get("/connexion").headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
