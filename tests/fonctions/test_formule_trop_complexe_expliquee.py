import openpyxl

from aides import texte


def test_formule_trop_complexe_expliquee(plan, client):
    wb = openpyxl.load_workbook(plan)
    wb["Synthèse"]["E2"] = "=SUM(E18:E20)"
    wb.save(plan)
    rep = client.get("/", follow_redirects=True)
    assert rep.status_code == 200 and "La case E2 de « Synthèse » contient une formule" in texte(rep)
    assert rep.request.path == "/fichier"
