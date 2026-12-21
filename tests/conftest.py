"""Les tests des pages entrent sans mot de passe ; test_connexion vérifie la vraie connexion.
Chaque test a ses propres dossiers : jamais le vrai config.json, les vraies sauvegardes ni l'état des banques."""
import sys
from pathlib import Path

import pytest

import tresora.app as appli

sys.path.insert(0, str(Path(__file__).parent))
from plan_essai import plan_essai  # noqa: E402


@pytest.fixture(autouse=True)
def deja_connecte(request, monkeypatch):
    if "sans_connexion_auto" not in request.keywords:
        monkeypatch.setattr(appli, "connecte", lambda: True)


@pytest.fixture(autouse=True)
def dossiers_isoles(tmp_path, monkeypatch):
    for nom in ("CONFIG", "SAUVEGARDES", "BANQUES", "FICHIERS"):
        monkeypatch.setattr(appli, nom, tmp_path / "donnees" / {"CONFIG": "config.json"}.get(nom, nom.lower()))
    (tmp_path / "donnees").mkdir()
    monkeypatch.setattr(appli, "DONNEES", tmp_path / "donnees")  # le plan par défaut n'est jamais cherché à côté des vrais
    monkeypatch.setattr(appli, "CLE", {"pem": ""})
    monkeypatch.setattr("time.sleep", lambda s: None)  # le délai après un mauvais mot de passe
    if appli.VERROU_ECRITURE.locked():
        raise AssertionError("le verrou d'écriture est resté pris par un test précédent")


@pytest.fixture
def plan(tmp_path):
    """Plan factice 2026 choisi comme fichier courant."""
    chemin = plan_essai(tmp_path / "Plan essai 2026.xlsx")
    appli.choisir_fichier(chemin)
    return chemin


@pytest.fixture
def client():
    cl = appli.app.test_client()
    cl.get("/connexion")
    with cl.session_transaction() as s:
        cl.jeton = s["csrf"]
    return cl


def pytest_configure(config):
    config.addinivalue_line("markers", "sans_connexion_auto: le test gère lui-même la connexion")
