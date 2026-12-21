def test_entetes_de_securite(plan, client):
    for url in ("/", "/operations", "/fichier", "/banques", "/connexion"):
        h = client.get(url).headers
        assert h["X-Frame-Options"] == "DENY" and "frame-ancestors 'none'" in h["Content-Security-Policy"], url
        assert h["X-Content-Type-Options"] == "nosniff" and h["Referrer-Policy"] == "no-referrer"
        assert h["Cache-Control"] == "no-store", url
    t = client.get("/fichier/telecharger")
    assert t.status_code == 200 and t.headers["Cache-Control"] == "no-store"
    assert "no-store" not in client.get("/static/app.css").headers.get("Cache-Control", "")
