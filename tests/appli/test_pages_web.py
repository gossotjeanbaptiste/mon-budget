import html

from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli


def test_pages_web(f27, tmp_path, monkeypatch):
    monkeypatch.setattr(appli, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr(appli, "SAUVEGARDES", tmp_path / "sauv")
    appli.choisir_fichier(f27)
    cl = appli.app.test_client()
    assert cl.get("/").status_code == 200
    page = cl.get("/operations")
    assert page.status_code == 200
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    form = {"date": "2027-01-12", "libelle": "Steam", "montant": "19,99", "compte": "Compte courant", "sens": "depense",
            "categorie": "Jeux et loisirs"}
    assert cl.post("/operations", data=form).status_code == 400  # sans jeton : refusé
    rep = cl.post("/operations", data=form | {"csrf": jeton}, follow_redirects=True)
    assert "Ajouté : Steam" in html.unescape(rep.get_data(as_text=True))
    ligne = next(o["ligne"] for o in classeur.operations(Classeur(f27)) if o["libelle"] == "Steam")
    assert cl.get(f"/operations/{ligne}").status_code == 200
    rep = cl.post(f"/operations/{ligne}", data={"csrf": jeton, "action": "supprimer", "empreinte": "vieux"}, follow_redirects=True)
    assert "rien n'a été modifié" in html.unescape(rep.get_data(as_text=True))
    rep = cl.post(f"/operations/{ligne}", data={"csrf": jeton, "action": "supprimer", "empreinte": "2027-01-12|Steam|-19.99"},
                  follow_redirects=True)
    assert "Supprimé : Steam" in html.unescape(rep.get_data(as_text=True))
    assert cl.get("/fichier").status_code == 200 and cl.get("/fichier/telecharger").status_code == 200
    # le vrai formulaire de la page contient le jeton, les comptes et les catégories
    page = html.unescape(cl.get("/operations").get_data(as_text=True))
    assert f'name="csrf" value="{jeton}"' in page and "<option >Livret A</option>" in page.replace("<option>", "<option >")
    assert "Mutuelle et santé</option>" in page and 'min="2027-01-01"' in page
    # rien n'est chargé depuis internet
    for url in ("/", "/operations", "/fichier", f"/operations/{ligne}"):
        assert "http" not in cl.get(url).get_data(as_text=True).split("</head>")[0]
    css = cl.get("/static/app.css")
    assert css.status_code == 200 and b".bg-blue-700" in css.data
    # mode sombre : bouton présent et couleurs sombres générées
    assert "basculerTheme(this)" in cl.get("/").get_data(as_text=True)
    assert b".dark\\:bg-zinc-900" in css.data and b"color-scheme:dark" in css.data
    assert "<script>" not in cl.get("/operations?q=<script>").get_data(as_text=True).split("</head>")[1]
