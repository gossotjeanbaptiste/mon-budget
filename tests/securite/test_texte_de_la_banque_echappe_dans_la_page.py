from datetime import date

from tresora import banques
import tresora.app as appli


def test_texte_de_la_banque_echappe_dans_la_page(plan, client):
    etat = banques.charger(appli.BANQUES)
    etat["a_valider"].append(banques._candidat("x2", date(2026, 3, 1), "<img src=x onerror=alert(1)>", -5.0,
                                               "Compte courant", "banque") | {"categorie": ""})
    banques.enregistrer(appli.BANQUES, etat)
    page = client.get("/banques").get_data(as_text=True)
    assert "<img src=x" not in page and "&lt;img src=x" in page
    rep = client.post("/banques/coller", data={"csrf": client.jeton, "adresse": "https://x/?error=x&error_description=<b>gras</b>"},
                      follow_redirects=True)
    assert "<b>gras</b>" not in rep.get_data(as_text=True) and "&lt;b&gt;gras" in rep.get_data(as_text=True)
