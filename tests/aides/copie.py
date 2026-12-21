from pathlib import Path
import pytest
import shutil


def copie(source, cible):
    if not source.is_file():
        pytest.skip(f"plan Excel introuvable : {source.name}")  # sur GitHub, les vrais plans ne sont pas là
    return Path(shutil.copy(source, cible))
