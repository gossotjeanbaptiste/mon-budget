from datetime import date

import tresora.app as appli


def test_fichier_par_defaut(tmp_path, monkeypatch):
    appli_dir = tmp_path / "Appli budget"
    appli_dir.mkdir()
    monkeypatch.setattr(appli, "DONNEES", appli_dir)
    monkeypatch.setattr(appli, "CONFIG", appli_dir / "config.json")
    nom = f"Plan Financier Janvier decembre {date.today().year}.xlsx"
    assert appli.fichier_actuel() == appli_dir / nom  # rien trouvé : l'appli démarre quand même
    (tmp_path / nom).write_bytes(b"")
    assert appli.fichier_actuel() == tmp_path / nom  # trouvé dans le dossier parent
    (appli.CONFIG).write_text('{"fichier": "E:\\\\absent.xlsx"}', encoding="utf-8")
    assert appli.fichier_actuel() == tmp_path / nom  # chemin d'un autre PC ignoré
