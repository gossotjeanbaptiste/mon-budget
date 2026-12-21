"""Les tests des pages entrent sans mot de passe ; test_connexion vérifie la vraie connexion."""
import pytest

import tresora.app as appli


@pytest.fixture(autouse=True)
def deja_connecte(request, monkeypatch):
    if "sans_connexion_auto" not in request.keywords:
        monkeypatch.setattr(appli, "connecte", lambda: True)


def pytest_configure(config):
    config.addinivalue_line("markers", "sans_connexion_auto: le test gère lui-même la connexion")
