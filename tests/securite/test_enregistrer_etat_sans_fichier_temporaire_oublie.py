import json

from tresora import banques


def test_enregistrer_etat_sans_fichier_temporaire_oublie(tmp_path):
    d = tmp_path / "etat"
    banques.enregistrer(d, {"app_id": "a"})
    banques.enregistrer(d, {"app_id": "b"})
    assert [f.name for f in d.iterdir()] == ["etat.json"]
    assert json.loads((d / "etat.json").read_text(encoding="utf-8"))["app_id"] == "b"
