import json

import pytest

import tresora.app as appli


def test_reglages_ecrits_d_un_coup(monkeypatch):
    appli.ecrire_config(proche="A")

    def coupure(*a):
        raise OSError("coupure")
    monkeypatch.setattr("os.replace", coupure)
    with pytest.raises(OSError):
        appli.ecrire_config(proche="B")
    assert json.loads(appli.CONFIG.read_text(encoding="utf-8")) == {"proche": "A"}
