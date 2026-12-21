import tresora.app as appli


def test_lancement(monkeypatch):
    import runpy
    import sys
    ouverts, lances = [], []
    monkeypatch.setattr("webbrowser.open", ouverts.append)
    monkeypatch.setattr(appli.app, "run", lambda host, port: lances.append((host, port)))
    for sans in ("1", ""):
        monkeypatch.setenv("BUDGET_SANS_NAVIGATEUR", sans)
        sys.modules.pop("tresora.__main__", None)
        runpy.run_module("tresora", run_name="__main__")
    assert ouverts == ["http://127.0.0.1:8765"] and lances == [("127.0.0.1", 8765)] * 2  # jamais 0.0.0.0 : rien depuis le réseau
