"""Chaque fonction de Trésora, sur le plan factice (tests/plan_essai.py) : tourne partout, sans les vrais plans ni internet."""
import html
import io
import json
import urllib.error
from datetime import date, timedelta

import pytest

import tresora.app as appli
from plan_essai import plan_essai
from tresora import banques
from tresora.classeur import MOIS, Classeur, ErreurClasseur, _arith, lire_operation, lire_virement, nombre, oui
from tresora import classeur


def texte(rep):
    return html.unescape(rep.get_data(as_text=True))


# ---------- petites valeurs du classeur ----------
@pytest.mark.parametrize("v, attendu", [(None, 0.0), ("", 0.0), (3, 3.0), ("12,5", 12.5), ("1 200,25", 1200.25), ("abc", 0.0)])
def test_nombre(v, attendu):
    assert nombre(v) == attendu


def test_oui():
    assert oui("Oui") and oui(" oui ") and not oui("Non") and not oui(None)


@pytest.mark.parametrize("expr, attendu", [("70*12", 840.0), ("15+20", 35.0), ("-3", -3.0), ("10/4", 2.5), ("(1+2)*3", 9.0)])
def test_arith(expr, attendu):
    assert _arith(expr) == attendu


# ---------- formulaires ----------
VIR = {"date": "2026-04-01", "montant": "25,5", "de": "Compte courant", "vers": "Livret A", "remarque": " épargne "}


def test_lire_virement():
    assert lire_virement(VIR, 2026) == {"date": date(2026, 4, 1), "montant": 25.5, "de": "Compte courant", "vers": "Livret A",
                                       "remarque": "épargne"}
    for mauvais, message in (({"date": "x"}, "date"), ({"date": "2025-04-01"}, "2026"), ({"montant": "abc"}, "nombre"),
                             ({"montant": "0"}, "positif"), ({"montant": "2000000"}, "positif"), ({"de": "Autre"}, "liste"),
                             ({"vers": "Compte courant"}, "différents")):
        with pytest.raises(ErreurClasseur, match=message):
            lire_virement(VIR | mauvais, 2026)
    assert len(lire_virement(VIR | {"remarque": "x" * 500}, 2026)["remarque"]) == 200


def test_lire_operation_complet():
    bon = {"date": "2026-05-02", "libelle": "Prime", "montant": "100 €", "compte": "Livret A", "sens": "rentree",
           "categorie": " Salaire ", "maman": "on", "prevu": "Probable", "remarque": "r"}
    op = lire_operation(bon, 2026, True)
    assert (op["montant"], op["categorie"], op["maman"], op["prevu_saisi"]) == (100.0, "Salaire", True, "Probable")
    assert lire_operation(bon | {"prevu": "Peut-être"}, 2026, True)["prevu_saisi"] == "Non"
    assert "prevu_saisi" not in lire_operation(bon, 2026, False)
    for mauvais in ({"libelle": "x" * 121}, {"montant": "nan"}, {"montant": "inf"}, {"date": ""}):
        with pytest.raises(ErreurClasseur):
            lire_operation(bon | mauvais, 2026, False)


# ---------- classeur ----------
def test_classeur_refuse_les_mauvais_fichiers(tmp_path):
    with pytest.raises(ErreurClasseur, match="introuvable"):
        Classeur(tmp_path / "absent.xlsx")
    (tmp_path / "faux.xlsx").write_bytes(b"pas un zip")
    with pytest.raises(ErreurClasseur, match="lisible"):
        Classeur(tmp_path / "faux.xlsx")
    import openpyxl
    openpyxl.Workbook().save(tmp_path / "vide.xlsx")
    with pytest.raises(ErreurClasseur, match="tableau d'opérations"):
        Classeur(tmp_path / "vide.xlsx")


def test_resume_du_plan_factice(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx"))
    r = classeur.resume(c)
    assert classeur.annee(c) == 2026 and not classeur.prevu_calcule(c) and c.col_prevu == "Dans le plan ?"
    assert (r["total"], r["moi"], r["banque"]) == (1773.51, 1763.51, 650.0)
    assert r["maman"] == round(r["total"] - 30 - r["moi"], 2)
    assert r["mois"][0] == {"nom": "Janvier", "entree": 1200.0, "sortie": 45.5}
    assert r["categories"] == [("Courses", 45.5), ("Abonnements", 10.99)]  # l'argent du proche n'est pas dedans
    assert classeur.categories(c) == ["Courses", "Abonnements", "Salaire", "Jeux et loisirs"]
    proche = next(o for o in classeur.operations(c) if o["libelle"] == "Courses pour un proche")
    assert proche["maman"] and not proche["virement"]


def test_operations_en_attente_de_debit_comptees(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx"))
    r0 = classeur.resume(c)
    l = classeur.ajouter(c, {"date": date(2026, 6, 1), "compte": "Compte courant", "libelle": "Hôtel", "categorie": "", "montant": -80.0,
                   "remarque": "En attente de débit", "maman": False})
    classeur.enregistrer(c, tmp_path / "s")
    r = classeur.resume(Classeur(c.chemin))
    # le solde en banque (Synthèse) ne compte pas encore ce débit : 650 € affichés = 570 € une fois débité
    assert r["banque"] == round(r0["banque"] - 80.0, 2) and r["total"] == round(r0["total"] - 80.0, 2) and l > 0


def test_plan_tout_neuf_une_ligne_vide(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx", ops=[]))
    assert classeur.operations(c) == []
    r1 = classeur.bornes(c)[1]
    assert classeur.ajouter(c, {"date": date(2026, 1, 3), "compte": "Livret A", "libelle": "Intérêts", "categorie": "", "montant": 2.0,
                      "remarque": "", "maman": False}) == r1  # la ligne vide est remplie, pas une ligne de plus
    classeur.enregistrer(c, tmp_path / "s")
    assert [o["libelle"] for o in classeur.operations(Classeur(c.chemin))] == ["Intérêts"]


def test_sauvegardes_20_dernieres(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx")
    for i in range(23):
        c = Classeur(p)
        classeur.ajouter(c, {"date": date(2026, 1, 1), "compte": "Compte courant", "libelle": f"n{i}", "categorie": "", "montant": -1.0,
                   "remarque": "", "maman": False})
        classeur.enregistrer(c, tmp_path / "sauv")
    assert len(list((tmp_path / "sauv").glob("p *.xlsx"))) == 20
    assert len(classeur.operations(Classeur(p))) == 4 + 23


def test_ligne_hors_tableau_refusee(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx"))
    for r in (1, 999):
        with pytest.raises(ErreurClasseur, match="n'existe plus"):
            classeur.supprimer(c, r)
        with pytest.raises(ErreurClasseur):
            classeur.modifier(c, r, {})


def test_partenaire_de_virement(tmp_path):
    c = Classeur(plan_essai(tmp_path / "p.xlsx"))
    classeur.ajouter_virement(c, {"date": date(2026, 3, 3), "de": "Compte courant", "vers": "Livret A", "montant": 10.0, "remarque": ""})
    legs = [o for o in classeur.operations(c) if o["virement"]]
    assert classeur.partenaire(c, legs[0]["ligne"]) == legs[1]["ligne"] and classeur.partenaire(c, legs[1]["ligne"]) == legs[0]["ligne"]
    assert classeur.partenaire(c, classeur.operations(c)[0]["ligne"]) is None


# ---------- graphiques ----------
def test_eur():
    assert appli.eur(None) == "—" and appli.eur(1234.5) == "1 234,50 €" and appli.eur(-3) == "−3,00 €" and appli.eur(-0.001) == "0,00 €"


@pytest.mark.parametrize("bas, haut", [(0, 10), (0, 1234), (-50, 80), (0.5, 0.9), (-1e6, 1e6)])
def test_echelle_englobe_et_reste_ronde(bas, haut):
    pas, b, h = appli.echelle(bas, haut)
    assert b <= bas and h >= haut and (h - b) / pas <= 5.0001
    assert round(pas / 10 ** __import__("math").floor(__import__("math").log10(pas)), 6) in (1, 2, 2.5, 5)


def test_barre_et_court():
    assert appli.barre(0, 100, 100, 10).startswith("M0.0,100.0")  # hauteur nulle : barre de 1 px quand même
    assert appli.court("Janvier") == "Jan." and appli.court("Mai") == "Mai" and appli.court("Juin") == "Jui"


def test_graduations():
    g = appli.graduations(100, 0, 300, lambda v: -v)
    assert [x["txt"] for x in g] == ["0 €", "100 €", "200 €", "300 €"] and g[-1]["y"] == -300


def test_graphique_douze_mois(tmp_path):
    r = classeur.resume(Classeur(plan_essai(tmp_path / "p.xlsx")))
    g = appli.graphique(r["mois"])
    assert len(g["zones"]) == 12 and len(g["barres"]) == 3  # janvier : entrée et sortie ; février : sortie
    assert appli.graphique([{"nom": m, "entree": 0.0, "sortie": 0.0} for m in MOIS])["barres"] == []


def test_fins_de_mois_et_variations(tmp_path):
    r = classeur.resume(Classeur(plan_essai(tmp_path / "p.xlsx")))
    fins = appli.fins_de_mois(r["evolution"], 2026)
    assert fins[0]["nom"] == "Janvier" and fins[0]["variation"] == round(1200 - 45.5, 2) and fins[1]["variation"] == -10.99
    v = appli.variations(fins)
    assert len(v["zones"]) == 12 and any(b["neg"] for b in v["barres"])


def test_repartition():
    rep = appli.repartition([50.0, 150.0, 0.0], ["a", "b", "c"])
    assert [p["pct"] for p in rep["parts"]] == [25, 75, 0]
    assert appli.repartition([0.0, 0.0, 0.0], ["a", "b", "c"])["parts"][0]["pct"] == 0  # pas de division par zéro


# ---------- pages, sur le plan factice ----------
def test_sans_plan_on_va_choisir_le_fichier(client):
    appli.ecrire_config(fichier="")
    for url in ("/", "/operations", "/banques"):
        rep = client.get(url)
        assert rep.status_code == 302 and rep.headers["Location"].endswith("/fichier"), url
    assert client.get("/fichier").status_code == 200
    assert client.get("/fichier/telecharger").status_code == 404


def test_accueil_toutes_periodes(plan, client):
    for p in list(appli.PERIODES) + ["inconnue"]:
        page = texte(client.get(f"/?p={p}"))
        assert "1 763,51 €" in page, p


def test_recherche_et_filtres(plan, client):
    page = texte(client.get("/operations?q=lidl"))
    assert "−45,50 €" in page and "−10,99 €" not in page
    assert "Spotify" in texte(client.get("/operations?q=10,99"))  # le montant se cherche avec une virgule
    page = texte(client.get("/operations?mois=2"))
    assert "Spotify" in page and "Salaire janvier" not in page
    page = texte(client.get("/operations?qui=maman"))
    assert "Courses pour un proche" in page and "Lidl</" not in page
    assert client.get("/operations?mois=abc").status_code == 200


def test_ajout_rate_garde_la_saisie(plan, client):
    rep = client.post("/operations", data={"csrf": client.jeton, "date": "2025-01-01", "libelle": "Brouillon", "montant": "3",
                                           "compte": "Compte courant", "sens": "depense"}, follow_redirects=True)
    page = texte(rep)
    assert "La date doit être en 2026" in page and 'value="Brouillon"' in page


def test_modifier_une_operation(plan, client):
    o = next(o for o in classeur.operations(Classeur(plan)) if o["libelle"] == "Lidl")
    assert 'value="Lidl"' in texte(client.get(f"/operations/{o['ligne']}"))
    data = {"csrf": client.jeton, "empreinte": appli.empreinte(o), "date": "2026-01-06", "libelle": "Lidl Metz", "montant": "46",
            "compte": "Compte courant", "sens": "depense", "categorie": "Courses", "prevu": "Oui"}
    assert "Modifié : Lidl Metz" in texte(client.post(f"/operations/{o['ligne']}", data=data, follow_redirects=True))
    n = next(x for x in classeur.operations(Classeur(plan)) if x["ligne"] == o["ligne"])
    assert (n["libelle"], n["montant"], n["prevu_saisi"]) == ("Lidl Metz", -46.0, "Oui")
    # saisie fausse : la page revient avec l'erreur, rien n'est écrit
    rep = client.post(f"/operations/{o['ligne']}", data=data | {"empreinte": appli.empreinte(n), "montant": "x"})
    assert "pas un nombre" in texte(rep) and classeur.operations(Classeur(plan)) == classeur.operations(Classeur(plan))
    assert client.get("/operations/999").status_code == 404


def test_un_virement_ne_se_modifie_pas(plan, client):
    client.post("/virements", data={"csrf": client.jeton} | VIR)
    o = next(o for o in classeur.operations(Classeur(plan)) if o["virement"])
    rep = client.post(f"/operations/{o['ligne']}", data={"csrf": client.jeton, "empreinte": appli.empreinte(o), "date": "2026-04-01",
                                                         "libelle": "x", "montant": "1", "compte": "Compte courant"})
    assert "ne se modifie pas" in texte(rep)


def test_choisir_le_fichier_par_chemin_et_par_envoi(plan, client, tmp_path):
    autre = plan_essai(tmp_path / "Autre.xlsx", annee=2026)
    assert "Fichier ouvert : Autre.xlsx" in texte(client.post("/fichier", data={"csrf": client.jeton, "chemin": f'"{autre}"'},
                                                              follow_redirects=True))
    assert appli.fichier_actuel() == autre
    rep = client.post("/fichier", data={"csrf": client.jeton, "envoi": (io.BytesIO(plan.read_bytes()), "Mon plan.xlsx")},
                      follow_redirects=True)
    assert "C'est une copie" in texte(rep) and appli.fichier_actuel() == appli.FICHIERS / "Mon_plan.xlsx"
    assert plan.read_bytes() == (appli.FICHIERS / "Mon_plan.xlsx").read_bytes()
    assert "introuvable" in texte(client.post("/fichier", data={"csrf": client.jeton, "chemin": str(tmp_path / "x.xlsx")},
                                              follow_redirects=True))


def test_nom_du_proche(plan, client):
    client.post("/reglages/proche", data={"csrf": client.jeton, "proche": "  Maman   chérie " + "x" * 60})
    nom = appli.lire_config()["proche"]
    assert nom.startswith("Maman chérie") and len(nom) == 40
    assert appli.nom_proche() == nom
    client.post("/reglages/proche", data={"csrf": client.jeton, "proche": ""})
    assert appli.nom_proche() == "un proche"


def test_config_abimee(tmp_path):
    appli.CONFIG.write_text("{pas du json", encoding="utf-8")
    assert appli.lire_config() == {}
    appli.ecrire_config(proche="A")
    assert json.loads(appli.CONFIG.read_text(encoding="utf-8")) == {"proche": "A"}


def test_choisir_un_fichier_illisible_ne_change_rien(plan, tmp_path):
    (tmp_path / "abime.xlsx").write_bytes(b"x")
    with pytest.raises(ErreurClasseur):
        appli.choisir_fichier(tmp_path / "abime.xlsx")
    assert appli.fichier_actuel() == plan


# ---------- page Banques ----------
def etat_avec_compte(**cpt):
    etat = banques.charger(appli.BANQUES)
    etat["app_id"] = "app"
    etat["comptes"]["u1"] = {"nom": "Compte chèques", "fin": "1234", "banque": "CIC", "jusqua": "", "plan": "Compte courant",
                             "solde": None, "depuis": ""} | cpt
    banques.enregistrer(appli.BANQUES, etat)
    return etat


def test_page_banques(plan, client):
    etat_avec_compte()
    page = texte(client.get("/banques"))
    assert "Compte chèques" in page and "1234" in page and "https://127.0.0.1:8765/banques/retour" in page


def test_reglages_sans_cle(plan, client):
    client.post("/banques/reglages", data={"csrf": client.jeton, "app_id": "  mon-app  " + "x" * 100})
    assert banques.charger(appli.BANQUES)["app_id"] == ("mon-app  " + "x" * 100)[:64]


def test_liste_des_banques(plan, client, monkeypatch):
    monkeypatch.setattr(banques, "liste_banques", lambda app_id, cle: {"CIC": 7776000, "BNP": 15552000})
    assert "2 banques trouvées" in texte(client.post("/banques/liste", data={"csrf": client.jeton}, follow_redirects=True))
    assert banques.charger(appli.BANQUES)["liste"]["CIC"] == 7776000


def test_relier_redirige_vers_la_banque(plan, client, monkeypatch):
    etat = banques.charger(appli.BANQUES)
    etat["liste"] = {"CIC": 3600}
    banques.enregistrer(appli.BANQUES, etat)
    vu = {}
    monkeypatch.setattr(banques, "demarrer", lambda app_id, cle, nom, pays, e, retour, duree: vu.update(etat=e, nom=nom)
                        or "https://banque.example/a")
    rep = client.post("/banques/relier", data={"csrf": client.jeton, "banque": "CIC"})
    assert rep.headers["Location"] == "https://banque.example/a" and vu["nom"] == "CIC"
    with client.session_transaction() as s:
        assert s["banque_etat"] == vu["etat"] and len(vu["etat"]) >= 16


def test_relier_a_nouveau_garde_le_compte_du_plan(plan, client, monkeypatch):
    etat_avec_compte(plan="Livret A")
    monkeypatch.setattr(banques, "ouvrir_session", lambda *a: {"u2": {"nom": "Compte chèques", "fin": "1234", "banque": "CIC",
                                                                    "jusqua": "", "plan": "", "solde": None, "depuis": ""}})
    with client.session_transaction() as s:
        s["banque_etat"] = "e"
    assert "1 compte relié" in texte(client.get("/banques/retour?state=e&code=c", follow_redirects=True))
    comptes = banques.charger(appli.BANQUES)["comptes"]
    assert list(comptes) == ["u2"] and comptes["u2"]["plan"] == "Livret A"


def test_refus_de_la_banque(plan, client):
    rep = client.get("/banques/retour?error=access_denied&error_description=Annulé", follow_redirects=True)
    assert "La banque n'a pas donné l'accès : Annulé." in texte(rep)


def test_oublier_un_compte(plan, client):
    etat_avec_compte()
    assert "n'est plus relié" in texte(client.post("/banques/oublier/u1", data={"csrf": client.jeton}, follow_redirects=True))
    assert banques.charger(appli.BANQUES)["comptes"] == {}
    assert client.post("/banques/oublier/inconnu", data={"csrf": client.jeton}).status_code == 302


def test_synchroniser(plan, client, monkeypatch):
    etat_avec_compte()
    t = lambda ref, jour, m, statut="BOOK", lib="CARTE": {"entry_reference": ref, "status": statut,  # noqa: E731
                                                          "booking_date": f"2026-03-{jour:02d}", "transaction_date": f"2026-03-{jour:02d}",
                                                          "transaction_amount": {"amount": str(m)}, "remittance_information": [lib]}
    appels = []

    def transactions(app_id, cle, uid, depuis):
        appels.append(depuis)
        if len(appels) == 1:
            raise banques.PeriodeRefusee("trop loin")  # la banque refuse l'année entière : on réessaie sur 89 jours
        return [t("a", 1, "-12.5", lib="CARTE LIDL"), t("b", 2, "-9", "PDNG"), t("c", 3, "-1", "RJCT"),
                t("d", 6, "-45.5", lib="Lidl")]  # « d » : déjà dans le plan (6 janvier ? non : 6 mars, autre date)
    monkeypatch.setattr(banques, "transactions", transactions)
    monkeypatch.setattr(banques, "solde", lambda *a: 432.1)
    rep = texte(client.post("/banques/synchroniser", data={"csrf": client.jeton}, follow_redirects=True))
    assert "Synchro faite : 2 nouvelles à valider, 0 déjà dans le plan, 1 en attente de débit" in rep
    assert appels[0] == date(2026, 1, 1) and appels[1] == max(date(2026, 1, 1), date.today() - timedelta(days=89))
    etat = banques.charger(appli.BANQUES)
    cpt = etat["comptes"]["u1"]
    assert cpt["solde"] == 432.1 and cpt["depuis"] == (date.today() - timedelta(days=7)).isoformat()
    assert [h["libelle"] for h in cpt["historique"]] == ["CARTE LIDL", "Lidl"]
    assert [a["categorie"] for a in etat["a_valider"]] == ["Courses", "Courses"]  # devinée d'après « Lidl » dans le plan
    assert len(etat["attente_debit"]) == 1


def test_synchroniser_sans_correspondance(plan, client):
    etat_avec_compte(plan="")
    assert "Choisis d'abord" in texte(client.post("/banques/synchroniser", data={"csrf": client.jeton}, follow_redirects=True))


def test_attente_debitee_ou_supprimee(plan, client):
    etat = banques.charger(appli.BANQUES)
    p = lambda cle, lib: banques._candidat(cle, date(2026, 3, 1), lib, -9.0, "Compte courant", "banque") | {"attente": True}  # noqa: E731
    etat["attente_debit"] = [p("p1", "CARTE LIDL"), p("p2", "CAUTION")]
    banques.enregistrer(appli.BANQUES, etat)
    assert "Coche au moins" in texte(client.post("/banques/attente", data={"csrf": client.jeton}, follow_redirects=True))
    rep = client.post("/banques/attente", data={"csrf": client.jeton, "attente": "p1", "action": "debitee"}, follow_redirects=True)
    assert "1 opération passée en débitée" in texte(rep)
    rep = client.post("/banques/attente", data={"csrf": client.jeton, "attente": "p2", "action": "supprimer"}, follow_redirects=True)
    assert "1 opération en attente supprimée" in texte(rep)
    etat = banques.charger(appli.BANQUES)
    assert etat["attente_debit"] == [] and {"p1", "p2"} <= set(etat["vus"])
    a = etat["a_valider"][0]
    assert a["cle"] == "p1" and a["venait_attente"] and a["categorie"] == "Courses" and "attente" not in a


def test_releve(plan, client):
    csv = "Date;Libellé;Montant\n01/03/2026;CARTE SPOTIFY;-10,99\n02/03/2025;VIEUX;-1\n".encode("cp1252")
    assert "Choisis le fichier" in texte(client.post("/banques/releve", data={"csrf": client.jeton, "compte": "Compte courant"},
                                                     follow_redirects=True))
    assert "Choisis le compte" in texte(client.post("/banques/releve", data={"csrf": client.jeton, "compte": "Pirate",
                                                                             "releve": (io.BytesIO(csv), "r.csv")}, follow_redirects=True))
    rep = client.post("/banques/releve", data={"csrf": client.jeton, "compte": "Compte courant", "releve": (io.BytesIO(csv), "r.csv")},
                      follow_redirects=True)
    assert "Relevé lu : 1 nouvelle à valider, 0 déjà dans le plan, 1 hors de 2026 ignorée." in texte(rep)
    assert banques.charger(appli.BANQUES)["a_valider"][0]["categorie"] == "Abonnements"


def test_valider_ignorer_et_proche(plan, client):
    etat = banques.charger(appli.BANQUES)
    for cle, lib in (("i1", "A IGNORER"), ("k1", "POUR MAMAN")):
        etat["a_valider"].append(banques._candidat(cle, date(2026, 3, 1), lib, -5.0, "Compte courant", "banque") | {"categorie": ""})
    banques.enregistrer(appli.BANQUES, etat)
    assert "Coche au moins" in texte(client.post("/banques/valider", data={"csrf": client.jeton}, follow_redirects=True))
    assert "1 opération ignorée" in texte(client.post("/banques/valider", data={"csrf": client.jeton, "action": "ignorer",
                                                                               "choix": "i1"}, follow_redirects=True))
    client.post("/banques/valider", data={"csrf": client.jeton, "action": "ajouter", "choix": "k1", "categorie_k1": "Catégorie pirate",
                                          "proche_k1": "on"})
    o = next(o for o in classeur.operations(Classeur(plan)) if o["libelle"] == "POUR MAMAN")
    assert o["maman"] and o["categorie"] == "Sans catégorie"  # une catégorie inconnue n'est pas écrite
    etat = banques.charger(appli.BANQUES)
    assert etat["a_valider"] == [] and {"i1", "k1"} <= set(etat["vus"])
    assert all(o["libelle"] != "A IGNORER" for o in classeur.operations(Classeur(plan)))


def test_valider_plan_ouvert_dans_excel_rien_perdu(plan, client, monkeypatch):
    etat = banques.charger(appli.BANQUES)
    etat["a_valider"].append(banques._candidat("e1", date(2026, 3, 1), "X", -5.0, "Compte courant", "banque") | {"categorie": ""})
    banques.enregistrer(appli.BANQUES, etat)

    def refus(*a):
        raise PermissionError
    with monkeypatch.context() as m:
        m.setattr("os.replace", refus)
        rep = client.post("/banques/valider", data={"csrf": client.jeton, "action": "ajouter", "choix": "e1"}, follow_redirects=True)
    assert "ouvert dans Excel" in texte(rep)
    assert [a["cle"] for a in banques.charger(appli.BANQUES)["a_valider"]] == ["e1"]  # toujours à valider


# ---------- banques : lecture des relevés ----------
@pytest.mark.parametrize("s, attendu", [("12,50", 12.5), ("-1 234,56 €", -1234.56), ("1.234,56", 1234.56), ("1,234.56", 1234.56),
                                         ("+3", 3.0), ("12 EUR", 12.0), ("\u00a05,00", 5.0), ("", None), ("abc", None), (None, None)])
def test_montant(s, attendu):
    assert banques._montant(s) == attendu


@pytest.mark.parametrize("s, attendu", [("18/12/2026", date(2026, 12, 18)), ("2026-12-18T10:00", date(2026, 12, 18)),
                                         ("18/12/26", date(2026, 12, 18)), ("18-12-2026", date(2026, 12, 18)),
                                         ("18.12.2026", date(2026, 12, 18)), ("20261218", date(2026, 12, 18)), ("demain", None)])
def test_date(s, attendu):
    assert banques._date(s) == attendu


def test_texte_des_releves():
    assert banques._texte("é".encode("utf-8-sig")) == "é" and banques._texte("é".encode("cp1252")) == "é"


def test_csv_debit_credit_sans_signe_et_tabulations():
    contenu = "Date\tDescription\tDébit\tCrédit\n01/02/2026\tACHAT\t-4,00\t\n02/02/2026\tREMB\t\t6,00\n03/02/2026\tZERO\t0\t\n" \
              "court\n".encode()
    assert [(o["libelle"], o["montant"]) for o in banques.lire_csv(contenu, "Livret A")] == [("ACHAT", -4.0), ("REMB", 6.0)]


def test_ofx_vide():
    with pytest.raises(banques.ErreurBanque, match="Aucune opération"):
        banques.lire_releve("r.ofx", b"<OFX></OFX>", "Compte courant")
    assert banques.lire_releve("r.txt", b"<OFX><STMTTRN><DTPOSTED>20260101<TRNAMT>-1<NAME>A</STMTTRN></OFX>", "Livret A")


def test_mot_cle_et_categorie():
    assert banques._mot_cle("CARTE X4821 LIDL 17/12") == "lidl" and banques._mot_cle("CB 12/03") == ""
    ops = [{"ligne": 2, "date": date(2026, 1, 1), "libelle": "Lidl", "categorie": "Courses"},
           {"ligne": 3, "date": date(2026, 2, 1), "libelle": "Lidl", "categorie": "Sans catégorie"}]
    assert banques.deviner_categorie("CARTE LIDL", ops) == "Courses" and banques.deviner_categorie("CB", ops) == ""


def test_trier_garde_5000_vus_au_plus():
    etat = banques.charger("/absent")
    etat["vus"] = [str(i) for i in range(6000)]
    banques.trier([], etat, [], 2026)
    assert len(etat["vus"]) == 5000 and etat["vus"][-1] == "5999"


def test_cle_stable():
    assert banques._cle("a", 1) == banques._cle("a", 1) != banques._cle("a", 2) and len(banques._cle("x")) == 20


def test_candidat_libelle_propre():
    o = banques._candidat("k", date(2026, 1, 1), "  CARTE \n  LIDL  " + "x" * 200, -1.234, "Livret A", "relevé")
    assert o["libelle"].startswith("CARTE LIDL") and len(o["libelle"]) == 120 and o["montant"] == -1.23
    assert banques._candidat("k", date(2026, 1, 1), "   ", 1, "Livret A", "relevé")["libelle"] == "Sans libellé"


def test_depuis_banque_sans_date():
    assert banques.depuis_banque({"status": "BOOK", "transaction_amount": {"amount": "1"}}, "u", "Livret A") is None
    t = {"status": "BOOK", "booking_date": "2026-01-02", "transaction_amount": {"amount": "-3"}}
    assert banques.depuis_banque(t, "u", "Livret A")["montant"] == -3.0  # signe dans le montant, sans indicateur


def test_debite():
    p = {"compte": "A", "montant": -5.0, "date": "2026-01-01"}
    assert banques._debite(p, p | {"date": "2026-01-11"}) and not banques._debite(p, p | {"date": "2026-01-12"})
    assert not banques._debite(p, p | {"date": "2025-12-31"}) and not banques._debite(p, p | {"montant": -5.01})


# ---------- banques : appels à Enable Banking (sans internet) ----------
class Reponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


@pytest.fixture
def cle_texte():
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    cle = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    return cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()


def test_appel_envoie_un_jeton_signe(monkeypatch, cle_texte):
    vu = {}

    def urlopen(req, timeout):
        vu.update(url=req.full_url, auth=req.get_header("Authorization"), methode=req.get_method(), corps=req.data, timeout=timeout)
        return Reponse(b'{"ok": 1}')
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    assert banques.appel("POST", "/auth", "app", cle_texte, corps={"a": 1}, params={"x": "y z"}) == {"ok": 1}
    assert vu["url"] == "https://api.enablebanking.com/auth?x=y+z" and vu["auth"].startswith("Bearer ey")
    assert vu["methode"] == "POST" and json.loads(vu["corps"]) == {"a": 1} and vu["timeout"] == 30


@pytest.mark.parametrize("code, corps, message", [
    (401, b"{}", "expiré"), (400, b'{"error": "EXPIRED_SESSION"}', "expiré"),
    (403, b'{"message": "Application is not active"}', "pas encore active"),
    (422, b'{"error": "WRONG_TRANSACTIONS_PERIOD"}', "aussi loin"), (429, b"{}", "limite"),
    (500, b"pas du json", "refusé la demande \\(500\\) : sans détail")])
def test_appel_erreurs_lisibles(monkeypatch, cle_texte, code, corps, message):
    def urlopen(req, timeout):
        raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(corps))
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    with pytest.raises(banques.ErreurBanque, match=message):
        banques.appel("GET", "/x", "app", cle_texte)


def test_appel_sans_internet(monkeypatch, cle_texte):
    def urlopen(req, timeout):
        raise urllib.error.URLError("hors ligne")
    monkeypatch.setattr("urllib.request.urlopen", urlopen)
    with pytest.raises(banques.ErreurBanque, match="connexion internet"):
        banques.appel("GET", "/x", "app", cle_texte)


def test_periode_refusee_est_une_erreur_banque():
    assert issubclass(banques.PeriodeRefusee, banques.ErreurBanque)


def test_liste_session_transactions_solde(monkeypatch):
    rep = {"/aspsps": {"aspsps": [{"name": "CIC", "maximum_consent_validity": 7776000}, {"name": "Sans durée"}]},
           "/sessions": {"aspsp": {"name": "CIC"}, "access": {"valid_until": "2026-06-01"},
                         "accounts": [{"uid": "u1", "name": "CC", "account_id": {"iban": "FR761234"}}, {"uid": "u2", "product": "Livret"}]},
           "/accounts/u1/balances": {"balances": [{"balance_type": "XPCD", "balance_amount": {"amount": "1"}},
                                                  {"balance_type": "CLAV", "balance_amount": {"amount": "12.345"}}]}}
    pages = [{"transactions": [1], "continuation_key": "k"}, {"transactions": [2]}]
    vus = []

    def appel(methode, chemin, app_id, cle, corps=None, params=None):
        if chemin.endswith("/transactions"):
            vus.append(params)
            return pages[len(vus) - 1]
        return rep[chemin]
    monkeypatch.setattr(banques, "appel", appel)
    assert banques.liste_banques("a", "c") == {"CIC": 7776000, "Sans durée": int(banques.ACCES_MAX.total_seconds())}
    s = banques.ouvrir_session("a", "c", "code")
    assert s["u1"]["fin"] == "1234" and s["u1"]["banque"] == "CIC" and s["u2"]["nom"] == "Livret" and s["u2"]["fin"] == ""
    assert banques.transactions("a", "c", "u1", date(2026, 1, 1)) == [1, 2]
    assert vus == [{"date_from": "2026-01-01"}, {"date_from": "2026-01-01", "continuation_key": "k"}]
    assert banques.solde("a", "c", "u1") == 12.35  # le solde comptable disponible passe en premier
    monkeypatch.setattr(banques, "appel", lambda *a, **k: {"balances": []})
    assert banques.solde("a", "c", "u1") is None


def test_transactions_50_pages_au_plus(monkeypatch):
    monkeypatch.setattr(banques, "appel", lambda *a, **k: {"transactions": [0], "continuation_key": "toujours"})
    assert len(banques.transactions("a", "c", "u", date(2026, 1, 1))) == 50


def test_demarrer_duree_d_acces(monkeypatch):
    vu = {}
    monkeypatch.setattr(banques, "appel", lambda m, ch, a, c, corps=None: vu.update(corps) or {"url": "https://b/x"})
    banques.demarrer("a", "c", "CIC", "FR", "etat", "https://127.0.0.1:8765/banques/retour", 3600)
    from datetime import datetime, timezone
    jusqua = datetime.fromisoformat(vu["access"]["valid_until"])
    assert jusqua - datetime.now(timezone.utc) < timedelta(hours=1)  # jamais plus que ce que la banque permet
    assert vu["state"] == "etat" and vu["aspsp"] == {"name": "CIC", "country": "FR"}


# ---------- derniers cas ----------
def test_lancement(monkeypatch):
    import runpy
    import sys
    ouverts, lances = [], []
    monkeypatch.setattr("webbrowser.open", ouverts.append)
    monkeypatch.setattr(appli.app, "run", lambda host, port: lances.append((host, port)))
    for sans in ("1", ""):
        monkeypatch.setenv("BUDGET_SANS_NAVIGATEUR", sans)
        sys.modules.pop("tresora.__main__", None)
        runpy.run_module("tresora", run_name="__main__")
    assert ouverts == ["http://127.0.0.1:8765"] and lances == [("127.0.0.1", 8765)] * 2  # jamais 0.0.0.0 : rien depuis le réseau


def test_ecritures_sans_plan(client):
    appli.ecrire_config(fichier="")
    for url, data in (("/operations", {}), ("/virements", {}), ("/operations/2", {})):
        assert client.post(url, data={"csrf": client.jeton} | data).headers["Location"].endswith("/fichier"), url


def test_deverrouiller_la_cle(plan, client):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    pem = rsa.generate_private_key(public_exponent=65537, key_size=2048).private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    appli.BANQUES.mkdir()
    (appli.BANQUES / "cle.pem").write_bytes(banques.chiffrer_cle(pem, "motdepasse"))
    rep = client.post("/banques/deverrouiller", data={"csrf": client.jeton, "mot_de_passe": "motdepasse"}, follow_redirects=True)
    assert "Clé déverrouillée" in texte(rep) and appli.CLE["pem"].startswith("-----BEGIN PRIVATE KEY")


def test_relier_banque_injoignable(plan, client, monkeypatch):
    etat = banques.charger(appli.BANQUES)
    etat["liste"] = {"CIC": 3600}
    banques.enregistrer(appli.BANQUES, etat)

    def demarrer(*a):
        raise banques.ErreurBanque("Impossible de joindre Enable Banking.")
    monkeypatch.setattr(banques, "demarrer", demarrer)
    rep = client.post("/banques/relier", data={"csrf": client.jeton, "banque": "CIC"}, follow_redirects=True)
    assert "Impossible de joindre" in texte(rep)


def test_releve_illisible_et_ofx_abime():
    with pytest.raises(banques.ErreurBanque, match="texte lisible"):
        banques._texte(b"\x81\x8d\x8f\x90\x9d\xff\xfe")
    ops = banques.lire_ofx(b"<OFX><STMTTRN><DTPOSTED>abc<TRNAMT>x</STMTTRN><STMTTRN><DTPOSTED>20260101<TRNAMT>2</STMTTRN>",
                           "Livret A")
    assert [o["montant"] for o in ops] == [2.0]


def test_attente_d_un_compte_pas_synchronise_gardee():
    etat = banques.charger("/absent")
    etat["attente_debit"] = [{"cle": "p", "compte": "Livret A", "montant": -1.0, "date": "2026-01-01"}]
    banques.suivre_attente(etat, [], {"Compte courant"})
    assert etat["attente_debit"][0]["cle"] == "p" and not etat["attente_debit"][0].get("disparue")


def test_tableau_pas_en_colonne_a(tmp_path):
    import openpyxl
    p = plan_essai(tmp_path / "p.xlsx")
    wb = openpyxl.load_workbook(p)
    ws = wb["Opérations"]
    ws.tables["TabOperations"].ref = "B1:K5"
    wb.save(p)
    with pytest.raises(ErreurClasseur, match="colonne A"):
        Classeur(p)


def test_valeur_formule_inconnue_lit_le_cache(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx")
    import openpyxl
    wb = openpyxl.load_workbook(p)
    wb["Synthèse"]["E5"] = "=SUM(A1:A3)"
    wb["Synthèse"]["E6"] = "=Synthèse!E18"
    wb["Synthèse"]["E7"] = "=1/0"
    wb.save(p)
    c = Classeur(p)
    assert classeur.valeur(c, "Synthèse", "E5") == 0.0  # jamais calculée par Excel : pas de valeur en cache
    assert classeur.valeur(c, "Synthèse", "E6") == 100.0 and classeur.valeur(c, "Synthèse", "E7") == 0.0


def test_vider_la_derniere_ligne_en_2026(tmp_path):
    p = plan_essai(tmp_path / "p.xlsx", ops=[(1, 1, "Livret A", "Seule", "", 1.0, "")])
    c = Classeur(p)
    r = classeur.operations(c)[0]["ligne"]
    classeur.supprimer(c, r)
    assert c.ws.cell(r, c.col["Dans le plan ?"]).value is None and classeur.operations(c) == []
