"""Tests : python -m pytest  (fichiers d'exemple : variables BUDGET_TEST_2027 et BUDGET_TEST_2026)."""
import html
import os
import shutil
from datetime import date
from pathlib import Path

import openpyxl
import pytest

import tresora.app as appli
from tresora.classeur import Classeur, ErreurClasseur, lire_operation
from tresora import classeur

def plan(annee):
    """Le plan de l'année, à côté de l'appli ou dans le dossier parent (sauf variable BUDGET_TEST_AAAA)."""
    nom = f"Plan Financier Janvier decembre {annee}.xlsx"
    if f := os.environ.get(f"BUDGET_TEST_{annee}"):
        return Path(f)
    return next((d / nom for d in (appli.DONNEES, appli.DONNEES.parent) if (d / nom).is_file()), appli.DONNEES / nom)


F2027, F2026 = plan(2027), plan(2026)


def copie(source, cible):
    if not source.is_file():
        pytest.skip(f"plan Excel introuvable : {source.name}")  # sur GitHub, les vrais plans ne sont pas là
    return Path(shutil.copy(source, cible))


@pytest.fixture
def f27(tmp_path):
    return copie(F2027, tmp_path / "plan2027.xlsx")


@pytest.fixture
def f26(tmp_path):
    return copie(F2026, tmp_path / "plan2026.xlsx")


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


def op(**k):
    base = {"date": date(2027, 1, 10), "compte": "Compte courant", "libelle": "McDonald's", "categorie": "Repas, cafés, snacks",
            "montant": -12.4, "remarque": "", "maman": False}
    return base | k


def test_ajout_modif_suppression_2027(f27, tmp_path):
    c = Classeur(f27)
    moi0, n0 = classeur.resume(c)["moi"], len(classeur.operations(c))
    classeur.ajouter(c, op())
    classeur.ajouter(c, op(libelle="Spotify", montant=-7.07, categorie="Abonnements"))
    classeur.ajouter(c, op(libelle="Lidl", montant=-30.0, maman=True))
    classeur.enregistrer(c, tmp_path / "sauv")

    c = Classeur(f27)
    r = classeur.resume(c)
    assert len(classeur.operations(c)) == n0 + 3
    assert r["moi"] == round(moi0 - 12.4 - 7.07, 2)
    assert next(x for x in r["charges"] if x["nom"] == "Spotify")["fait"] == 7.07
    r0, r1 = classeur.bornes(c)
    assert c.table.ref == f"A1:J{r1}" and r1 - r0 == n0 + 3
    # formules de tableau recopiées, listes déroulantes remises (dont les catégories)
    assert str(c.ws.cell(r1, 2).value).startswith("=IF(") and str(c.ws.cell(r1, 8).value).startswith("=IF(")
    assert any("Par catégorie" in (d.formula1 or "") for d in c.ws.data_validations.dataValidation)
    assert len(list((tmp_path / "sauv").glob("*.xlsx"))) == 1

    ligne = next(o["ligne"] for o in classeur.operations(c) if o["libelle"] == "McDonald's")
    classeur.modifier(c, ligne, op(montant=-20.0))
    classeur.supprimer(c, next(o["ligne"] for o in classeur.operations(c) if o["libelle"] == "Lidl"))
    classeur.enregistrer(c, tmp_path / "sauv")
    c = Classeur(f27)
    assert [o["libelle"] for o in classeur.operations(c)][-2:] == ["McDonald's", "Spotify"]
    assert classeur.resume(c)["moi"] == round(moi0 - 20 - 7.07, 2)


def test_supprimer_la_derniere_ligne_garde_le_tableau(f27, tmp_path):
    c = Classeur(f27)
    for o in list(classeur.operations(c)):
        classeur.supprimer(c, o["ligne"])
    classeur.ajouter(c, op())
    classeur.enregistrer(c, tmp_path)
    c = Classeur(f27)
    classeur.supprimer(c, classeur.operations(c)[0]["ligne"])
    classeur.enregistrer(c, tmp_path)
    c = Classeur(f27)
    assert classeur.operations(c) == [] and classeur.bornes(c)[1] == classeur.bornes(c)[0] + 1


def test_2026_prevu_manuel(f26, tmp_path):
    c = Classeur(f26)
    assert not classeur.prevu_calcule(c)
    moi0 = classeur.resume(c)["moi"]
    classeur.ajouter(c, op(date=date(2026, 12, 17), prevu_saisi="Oui", montant=-5.0))
    classeur.enregistrer(c, tmp_path)
    c = Classeur(f26)
    dern = classeur.operations(c)[-1]
    assert dern["prevu_saisi"] == "Oui" and classeur.resume(c)["moi"] == round(moi0 - 5, 2)


def test_formulaire():
    bon = {"date": "2027-03-02", "libelle": " Steam ", "montant": "19,99", "compte": "Compte courant", "sens": "depense"}
    assert lire_operation(bon, 2027, False)["montant"] == -19.99
    for mauvais in ({"date": "2026-03-02"}, {"montant": "abc"}, {"montant": "-3"}, {"libelle": ""}, {"compte": "Autre"}):
        with pytest.raises(ErreurClasseur):
            lire_operation(bon | mauvais, 2027, False)


def test_fichier_ouvert_dans_excel(f27, tmp_path, monkeypatch):
    c = Classeur(f27)
    classeur.ajouter(c, op())

    def refus(*a):
        raise PermissionError

    monkeypatch.setattr("os.replace", refus)
    with pytest.raises(ErreurClasseur, match="ouvert dans Excel"):
        classeur.enregistrer(c, tmp_path)
    assert not list(f27.parent.glob("tmp*.xlsx"))  # pas de fichier temporaire oublié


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


def test_solde_dans_le_temps(f26, f27):
    for f in (f26, f27):
        r = classeur.resume(Classeur(f))
        ev = r["evolution"]
        # la courbe finit sur les montants des tuiles, et les dates sont dans l'ordre, sans doublon
        assert ev[-1][1:3] == (r["moi"], r["total"])
        # les comptes partent de leur solde de départ et suivent les opérations
        assert len(ev[-1]) == 6 and appli.courbe(ev, r["annee"], cols=(3, 4, 5), W=1000)["traces"][2].startswith("M")
        assert [p[0] for p in ev] == sorted({p[0] for p in ev})
        fins = appli.fins_de_mois(ev, r["annee"])
        # les variations mensuelles s'additionnent jusqu'au dernier solde
        assert round(ev[0][1] + sum(x["variation"] for x in fins), 2) == fins[-1]["moi"]
        for periode in appli.PERIODES:
            s = appli.courbe(ev, r["annee"], periode=periode)
            debut = s["debut"][0]
            # la fenêtre part du solde reporté à sa date de début, et la variation = fin − début
            attendu = [p for p in ev if p[0] <= debut][-1]
            assert s["debut"][1:] == attendu[1:] and s["fin"] == ev[-1]
            assert s["variations"] == [round(ev[-1][1] - attendu[1], 2), round(ev[-1][2] - attendu[2], 2)]
            assert debut >= date(r["annee"], 1, 1) and s["traces"][0].startswith("M")
        cpt = appli.courbe(ev, r["annee"], cols=(3, 4, 5), axes=False)
        assert len(cpt["traces"]) == 3 and len(ev[-1]) == 6


def test_periode_sans_operation():
    plat = [(date(2027, 1, 1), 50.0, 80.0, 10.0, 60.0, 10.0)]  # aucune opération : échelle plate
    s = appli.courbe(plat, 2027, periode="1m")
    assert s["variations"] == [0, 0] and s["lignes"]
    assert appli.repartition([-3.0, 90.0, 10.0], ["a", "b", "c"])["parts"][0]["pct"] == 0


def test_virement_entre_mes_comptes(f27, tmp_path, monkeypatch):
    avant = classeur.resume(Classeur(f27))
    monkeypatch.setattr(appli, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr(appli, "SAUVEGARDES", tmp_path / "sauv")
    appli.choisir_fichier(f27)
    cl = appli.app.test_client()
    cl.get("/operations")
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    form = {"csrf": jeton, "date": "2027-02-03", "montant": "50", "de": "Livret jeune", "vers": "Compte courant"}
    assert "doivent être différents" in html.unescape(cl.post("/virements", data=form | {"vers": "Livret jeune"},
                                                             follow_redirects=True).get_data(as_text=True))
    assert "Virement ajouté" in html.unescape(cl.post("/virements", data=form, follow_redirects=True).get_data(as_text=True))
    c = Classeur(f27)
    r = classeur.resume(c)
    legs = [o for o in classeur.operations(c) if o["virement"]]
    # 2 lignes, ni dépense ni rentrée ni maman ; les totaux ne bougent pas, les comptes si
    assert sorted(o["montant"] for o in legs) == [-50, 50] and not any(o["maman"] for o in legs)
    assert (r["moi"], r["total"], r["maman"], r["mois"]) == (avant["moi"], avant["total"], avant["maman"], avant["mois"])
    assert r["evolution"][-1][3] - avant["evolution"][-1][3] == 50 and r["evolution"][-1][4] - avant["evolution"][-1][4] == -50
    assert c.ws.cell(legs[0]["ligne"], c.col["À exclure ?"]).value == "Oui"
    # supprimer une ligne supprime les deux
    o = legs[0]
    rep = cl.post(f"/operations/{o['ligne']}", data={"csrf": jeton, "action": "supprimer", "empreinte": appli.empreinte(o)},
                  follow_redirects=True)
    assert "l'autre ligne du virement" in html.unescape(rep.get_data(as_text=True))
    assert not any(o["virement"] for o in classeur.operations(Classeur(f27)))


def test_banques_valider_virement_livret(f27, tmp_path, monkeypatch):
    from tresora import banques
    monkeypatch.setattr(appli, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr(appli, "SAUVEGARDES", tmp_path / "sauv")
    monkeypatch.setattr(appli, "BANQUES", tmp_path / "banques")
    appli.choisir_fichier(f27)
    avant = classeur.resume(Classeur(f27))
    etat = banques.charger(appli.BANQUES)
    banques.trier([banques._candidat("v1", date(2027, 3, 1), "VIR LIVRET JEUNE", 40.0, "Compte courant", "banque"),
                   banques._candidat("d1", date(2027, 3, 2), "CARTE LIDL", -12.5, "Compte courant", "banque")],
                  etat, classeur.operations(Classeur(f27)), 2027)
    banques.enregistrer(appli.BANQUES, etat)
    cl = appli.app.test_client()
    assert "↔ Virement avec Livret jeune" in cl.get("/banques").get_data(as_text=True)
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    rep = cl.post("/banques/valider", data={"csrf": jeton, "action": "ajouter", "choix": ["v1", "d1"],
                                            "categorie_v1": "virement:Livret jeune", "categorie_d1": ""}, follow_redirects=True)
    assert "2 opérations ajoutées" in html.unescape(rep.get_data(as_text=True))
    c = Classeur(f27)
    r = classeur.resume(c)
    legs = [o for o in classeur.operations(c) if o["virement"] and o["date"] == date(2027, 3, 1)]
    assert sorted((o["compte"], o["montant"]) for o in legs) == [("Compte courant", 40.0), ("Livret jeune", -40.0)]
    assert round(r["total"] - avant["total"], 2) == -12.5  # le virement ne change pas le total, la dépense si
    assert banques.charger(appli.BANQUES)["a_valider"] == []


@pytest.mark.sans_connexion_auto
def test_connexion(tmp_path, monkeypatch):
    monkeypatch.setattr(appli, "CONFIG", tmp_path / "config.json")
    monkeypatch.setattr("time.sleep", lambda s: None)
    cl = appli.app.test_client()
    assert cl.get("/operations").headers["Location"].endswith("/connexion")  # tout passe par la connexion
    page = cl.get("/connexion").get_data(as_text=True)
    assert "Créer le mot de passe" in page and 'class="intro"' in page
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    assert "pas identiques" in cl.post("/connexion", data={"csrf": jeton, "mot_de_passe": "secret123", "confirmation": "autre1234"}).get_data(as_text=True)
    assert cl.post("/connexion", data={"csrf": jeton, "mot_de_passe": "secret123", "confirmation": "secret123"}).status_code == 302
    assert "secret123" not in appli.CONFIG.read_text(encoding="utf-8")  # seule une empreinte est gardée
    assert cl.get("/fichier").status_code == 200
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    cl.post("/deconnexion", data={"csrf": jeton})
    assert cl.get("/fichier").status_code == 302
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    assert "Se connecter" in cl.get("/connexion").get_data(as_text=True)
    assert "incorrect" in cl.post("/connexion", data={"csrf": jeton, "mot_de_passe": "mauvais00"}).get_data(as_text=True)
    assert cl.post("/connexion", data={"csrf": jeton, "mot_de_passe": "secret123"}).status_code == 302
    assert cl.get("/fichier").status_code == 200


def test_quitter(monkeypatch):
    arrets = []
    monkeypatch.setattr("threading.Timer", lambda delai, f, args: type("T", (), {"start": lambda s: arrets.append(f)})())
    cl = appli.app.test_client()
    cl.get("/connexion")
    with cl.session_transaction() as s:
        jeton = s["csrf"]
    assert cl.post("/quitter").status_code == 400  # sans jeton : refusé
    rep = cl.post("/quitter", data={"csrf": jeton})
    assert "Trésora est fermé" in rep.get_data(as_text=True) and arrets == [appli.os._exit]


def test_modifier_efface_vraiment(f27, tmp_path):
    c = Classeur(f27)
    r = classeur.ajouter(c, op(remarque="En attente de débit", categorie="Repas, cafés, snacks"))
    classeur.modifier(c, r, op(remarque="", categorie=""))
    classeur.enregistrer(c, tmp_path)
    o = next(o for o in classeur.operations(Classeur(f27)) if o["ligne"] == r)
    assert o["remarque"] == "" and o["categorie"] == "Sans catégorie"
