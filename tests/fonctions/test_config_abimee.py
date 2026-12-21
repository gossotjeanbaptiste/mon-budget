import json

import tresora.app as appli


def test_config_abimee(tmp_path):
    appli.CONFIG.write_text("{pas du json", encoding="utf-8")
    assert appli.lire_config() == {}
    appli.ecrire_config(proche="A")
    assert json.loads(appli.CONFIG.read_text(encoding="utf-8")) == {"proche": "A"}
