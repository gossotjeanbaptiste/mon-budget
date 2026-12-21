from pathlib import Path
import json


def charger(dossier):
    f = Path(dossier) / "etat.json"
    try:
        etat = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        etat = {}
    for k, v in (("app_id", ""), ("liste", {}), ("en_attente", {}), ("comptes", {}), ("a_valider", []), ("vus", []), ("attente_debit", []), ("attente_validee", [])):
        etat.setdefault(k, v)
    return etat
