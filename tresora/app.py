"""Appli web locale « Trésora » : lit et modifie ton plan financier Excel."""
import json
import math
import os
import secrets
import sys
import threading
import time
import urllib.parse
from datetime import date, timedelta
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, send_file, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from . import banques
from .classeur import COMPTES, MOIS, Classeur, ErreurClasseur, lire_operation, lire_virement

ICI = Path(__file__).resolve().parent.parent  # dossier de l'appli : config, sauvegardes et plans Excel y restent
# version installée (.msi) : le dossier d'installation est remplacé à chaque mise à jour, les données vont dans %APPDATA%
DONNEES = Path(os.environ.get("APPDATA", Path.home())) / "Tresora" if getattr(sys, "frozen", False) else ICI
DONNEES.mkdir(parents=True, exist_ok=True)
CONFIG = DONNEES / "config.json"
SAUVEGARDES = DONNEES / "sauvegardes"
FICHIERS = DONNEES / "fichiers"
BANQUES = DONNEES / "banques"  # identifiant Enable Banking, clé privée chiffrée, comptes reliés : jamais dans le dépôt
CLE = {"pem": ""}  # clé Enable Banking déchiffrée : en mémoire seulement, oubliée à l'arrêt de l'appli
PORT = 8765


def par_defaut():
    """Le plan de l'année en cours, à côté de l'appli puis dans le dossier parent (le premier qui existe)."""
    nom = f"Plan Financier Janvier decembre {date.today().year}.xlsx"
    return next((d / nom for d in (DONNEES, DONNEES.parent) if (d / nom).is_file()), DONNEES / nom)

app = Flask(__name__, template_folder=ICI / "web" / "templates", static_folder=ICI / "web" / "static")
app.secret_key = secrets.token_hex(32)  # nouveau à chaque lancement : rien à garder secret sur le disque
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def lire_config():
    try:
        return json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def ecrire_config(**k):
    CONFIG.write_text(json.dumps(lire_config() | k, ensure_ascii=False), encoding="utf-8")


def fichier_actuel():
    if f := lire_config().get("fichier"):
        if Path(f).is_file():  # un chemin venu d'un autre PC (E:\...) ne doit pas masquer le plan trouvé ici
            return Path(f)
    return par_defaut()


def choisir_fichier(chemin):
    Classeur(chemin)  # refuse un fichier illisible avant de l'enregistrer comme fichier courant
    ecrire_config(fichier=str(chemin))


def nom_proche():
    """Personne pour qui une partie de l'argent est mise à part (« À exclure ? » dans l'Excel)."""
    return lire_config().get("proche") or "un proche"


def ouvrir():
    try:
        return Classeur(fichier_actuel())
    except ErreurClasseur as e:
        flash(str(e), "erreur")
        return None


@app.before_request
def jeton_csrf():
    # Une autre page web ouverte dans le navigateur ne doit pas pouvoir modifier ton fichier.
    session.setdefault("csrf", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("csrf") != session["csrf"]:
        abort(400, "Formulaire expiré : recharge la page.")


def connecte():
    return session.get("connecte") is True


@app.before_request
def exiger_connexion():
    # Après le jeton CSRF : toute page demande le mot de passe, une fois par lancement (la clé de session change à chaque fois).
    if not connecte() and request.endpoint not in ("connexion", "static"):
        return redirect(url_for("connexion"))


@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    empreinte_mdp = lire_config().get("mot_de_passe")
    erreur = ""
    if request.method == "POST":
        mdp = request.form.get("mot_de_passe", "")
        if not empreinte_mdp:  # premier lancement : on choisit le mot de passe
            if len(mdp) < 8:
                erreur = "Choisis un mot de passe d'au moins 8 caractères."
            elif mdp != request.form.get("confirmation", ""):
                erreur = "Les deux mots de passe ne sont pas identiques."
            else:
                ecrire_config(mot_de_passe=generate_password_hash(mdp))
        elif not check_password_hash(empreinte_mdp, mdp):
            time.sleep(1)  # ralentit les essais au hasard
            erreur = "Mot de passe incorrect."
        if not erreur:
            session.clear()  # nouvelle session : un ancien cookie ne sert à rien après la connexion
            session["connecte"] = True
            return redirect(url_for("accueil"))
    return render_template("connexion.html", premier=not empreinte_mdp, erreur=erreur,
                           csrf=session.setdefault("csrf", secrets.token_hex(16)))


@app.post("/quitter")
def quitter():
    session.clear()
    # Arrête l'appli juste après avoir envoyé la page (la fenêtre du lanceur se ferme seule)  :
    # chaque écriture Excel est terminée avant la réponse de sa requête, rien n'est perdu.
    threading.Timer(0.5, os._exit, (0,)).start()
    return render_template("connexion.html", ferme=True)


@app.post("/deconnexion")
def deconnexion():
    session.clear()
    CLE["pem"] = ""  # verrouiller Trésora verrouille aussi la clé bancaire
    return redirect(url_for("connexion"))


@app.context_processor
def commun():
    return {"csrf": session.get("csrf"), "nom_fichier": fichier_actuel().name, "eur": eur, "proche": nom_proche()}


def eur(v):
    if v is None:
        return "—"
    s = f"{abs(v):,.2f}".replace(",", " ").replace(".", ",")
    return ("−" if v < -0.004 else "") + s + " €"


def echelle(bas, haut):
    """Graduations « rondes » (1, 2, 2,5, 5 × 10ⁿ), au plus 5 intervalles, englobant [bas, haut]."""
    ordre = 10 ** math.floor(math.log10((haut - bas) / 5))
    pas = next(k * ordre for k in (1, 2, 2.5, 5, 10) if (haut - bas) / (k * ordre) <= 5)
    return pas, pas * math.floor(bas / pas), pas * math.ceil(haut / pas)


def barre(x, base, bout, bw):
    """Barre de largeur bw posée sur la ligne base, arrondie (4 px) du côté bout."""
    if abs(bout - base) < 1:
        bout = base - 1 if bout <= base else base + 1
    s = 1 if bout > base else -1
    r = min(4, abs(bout - base) / 2, bw / 2)
    return (f"M{x:.1f},{base:.1f}V{bout - s * r:.1f}q0,{s * r:.1f} {r:.1f},{s * r:.1f}h{bw - 2 * r:.1f}"
            f"q{r:.1f},0 {r:.1f},{-s * r:.1f}V{base:.1f}z")


def graduations(pas, bas, haut, y):
    n = round((haut - bas) / pas)
    return [{"y": y(v), "txt": f"{v:,.0f} €".replace(",", " ").replace("-", "−")} for v in [bas + pas * k for k in range(n + 1)]]


def court(nom):
    return nom[:3] + ("." if len(nom) > 4 else "")


def graphique(mois):
    """Géométrie du graphique en barres (rentrées / dépenses par mois), calculée ici pour un SVG sans JavaScript."""
    W, H, G, B, T = 640, 240, 48, 24, 10
    pas, bas, sommet = echelle(0, max([10.0] + [max(m["entree"], m["sortie"]) for m in mois]))
    y = lambda v: T + (H - T - B) * (1 - v / sommet)  # noqa: E731
    cw = (W - G) / 12
    bw = min(18, cw / 2 - 4)
    barres = []
    for i, m in enumerate(mois):
        cx = G + cw * i + cw / 2
        for x, v, cls in ((cx - bw - 1, m["entree"], "fill-blue-600 dark:fill-blue-500"), (cx + 1, m["sortie"], "fill-orange-500 dark:fill-orange-600")):
            if v > 0:
                barres.append({"d": barre(x, y(0), y(v), bw), "cls": cls})
    zones = [{"x": G + cw * i, "w": cw, "cx": G + cw * i + cw / 2, "nom": m["nom"],
              "court": court(m["nom"]), "entree": m["entree"], "sortie": m["sortie"]}
             for i, m in enumerate(mois)]
    return {"W": W, "H": H, "G": G, "B": B, "T": T, "barres": barres, "lignes": graduations(pas, bas, sommet, y), "zones": zones}


PERIODES = {"1m": ("1 mois", 30), "3m": ("3 mois", 91), "6m": ("6 mois", 182), "an": ("Année", None)}


def fin_courbe(evolution, annee):
    """La courbe s'arrête à aujourd'hui (ou à la dernière opération si elle est plus tard)."""
    return max(evolution[-1][0], min(date.today(), date(annee, 12, 31)))


def fins_de_mois(evolution, annee):
    """Soldes à chaque fin de mois écoulé, et ce que « À moi » a gagné ou perdu sur le mois."""
    fin, fins, avant = fin_courbe(evolution, annee), [], evolution[0][1]
    for i, nom in enumerate(MOIS):
        if date(annee, i + 1, 1) > fin:
            break
        borne = date(annee + 1, 1, 1) if i == 11 else date(annee, i + 2, 1)
        p = [p for p in evolution if p[0] < borne][-1]
        fins.append({"nom": nom, "court": court(nom), "p": p, "moi": p[1], "variation": round(p[1] - avant, 2)})
        avant = p[1]
    return fins


def courbe(evolution, annee, cols=(1, 2), W=640, H=240, periode="an", axes=True):
    """Courbes en escalier des colonnes cols de evolution sur la période (fenêtre qui finit à fin_courbe).
    L'échelle suit les valeurs de la fenêtre ; aire sous la première courbe ; zones de survol pour l'infobulle."""
    G, B, T = (56, 24, 12) if axes else (0, 2, 2)
    fin = fin_courbe(evolution, annee)
    jours = PERIODES.get(periode, PERIODES["an"])[1]
    debut = date(annee, 1, 1) if jours is None else max(date(annee, 1, 1), fin - timedelta(days=jours))
    # La fenêtre commence avec le solde « reporté » du dernier point avant son début.
    avant = [p for p in evolution if p[0] <= debut]
    pts = [(debut, *avant[-1][1:])] + [p for p in evolution if debut < p[0] <= fin]
    if jours is None:
        fin_x = date(annee, 12, 31)  # sur l'année, l'axe va jusqu'à fin décembre
    else:
        fin_x = fin
    nb = max((fin_x - debut).days, 1)
    vals = [p[i] for p in pts for i in cols]
    bas, haut = min(vals), max(vals)
    marge = max((haut - bas) * 0.08, 5)  # jamais une échelle plate (log10(0))
    pas, bas, haut = echelle(bas - marge, haut + marge)
    x = lambda d: G + (W - G) * min(max((d - debut).days, 0), nb) / nb  # noqa: E731
    y = lambda v: T + (H - T - B) * (haut - v) / (haut - bas)  # noqa: E731

    def trace(i):
        d = f"M{x(pts[0][0]):.1f},{y(pts[0][i]):.1f}"
        for p in pts[1:]:
            d += f"H{x(p[0]):.1f}V{y(p[i]):.1f}"
        return d + f"H{x(fin):.1f}"

    zones = []
    for k, p in enumerate(pts):
        x0, x1 = x(p[0]), x(pts[k + 1][0]) if k + 1 < len(pts) else x(fin) + 2
        zones.append({"x": x0, "w": max(x1 - x0, 2), "p": p, "ys": [y(p[i]) for i in cols], "date": p[0].strftime("%d/%m/%Y")})

    if (fin_x - debut).days <= 45:
        reperes = [{"cx": x(debut + timedelta(days=k)), "court": (debut + timedelta(days=k)).strftime("%d/%m")}
                   for k in range(0, nb + 1, 7)]
    else:
        reperes = [{"cx": x(date(annee, i + 1, 15)), "court": court(n)} for i, n in enumerate(MOIS)
                   if debut <= date(annee, i + 1, 15) <= fin_x]
    reperes = [m for m in reperes if G + 16 <= m["cx"] <= W - 16]  # pas d'étiquette coupée au bord
    t0 = trace(cols[0])
    return {"W": W, "H": H, "G": G, "B": B, "T": T, "lignes": graduations(pas, bas, haut, y) if axes else [],
            "zero": y(0), "traces": [trace(i) for i in cols], "aire": f"{t0}V{H - B:.1f}H{x(pts[0][0]):.1f}Z",
            "zones": zones, "mois": reperes if axes else [], "bouts": [(x(fin), y(pts[-1][i])) for i in cols],
            "debut": pts[0], "fin": pts[-1],
            "variations": [round(pts[-1][i] - pts[0][i], 2) for i in cols]}


def repartition(soldes, noms):
    """Anneau : part de chaque compte dans le total (un solde négatif compte pour 0 dans l'anneau)."""
    total = sum(max(v, 0) for v in soldes) or 1
    R, ecart = 70, 2  # 2 px de vide entre deux parts
    tour = 2 * math.pi * R
    parts, deja = [], 0.0
    for nom, v in zip(noms, soldes):
        longueur = tour * max(v, 0) / total
        parts.append({"nom": nom, "valeur": v, "pct": round(100 * max(v, 0) / total),
                      "dash": f"{max(longueur - ecart, 0):.2f} {tour:.2f}", "offset": f"{-deja:.2f}"})
        deja += longueur
    return {"R": R, "parts": parts}


def variations(fins):
    """Barres « gagné / perdu » par mois, de part et d'autre de zéro (graphique étroit, d'où W plus petit)."""
    W, H, G, B, T = 380, 240, 48, 24, 10
    vals = [f["variation"] for f in fins]
    pas, bas, haut = echelle(min([-10.0] + vals), max([10.0] + vals))
    y = lambda v: T + (H - T - B) * (haut - v) / (haut - bas)  # noqa: E731
    cw = (W - G) / 12
    bw = min(24, cw - 8)
    barres = [{"d": barre(G + cw * i + (cw - bw) / 2, y(0), y(f["variation"]), bw),
               "cls": "fill-blue-600 dark:fill-blue-500" if f["variation"] >= 0 else "fill-orange-500 dark:fill-orange-600",
               "neg": f["variation"] < 0}
              for i, f in enumerate(fins) if f["variation"]]
    zones = [{"x": G + cw * i, "w": cw, "cx": G + cw * i + cw / 2, "court": court(n), "nom": n,
              "variation": fins[i]["variation"] if i < len(fins) else None} for i, n in enumerate(MOIS)]
    return {"W": W, "H": H, "G": G, "B": B, "T": T, "lignes": graduations(pas, bas, haut, y), "zero": y(0),
            "barres": barres, "zones": zones}


@app.get("/")
def accueil():
    c = ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    r = c.resume()
    ev, an = r["evolution"], r["annee"]
    periode = request.args.get("p") if request.args.get("p") in PERIODES else "an"
    fins = fins_de_mois(ev, an)
    return render_template(
        "index.html", r=r, g=graphique(r["mois"]), v=variations(fins), fins=fins, periode=periode, PERIODES=PERIODES,
        s=courbe(ev, an, W=900, H=300, periode=periode),
        comptes=[courbe(ev, an, cols=(3 + i,), W=160, H=44, periode=periode, axes=False) for i in range(len(COMPTES))],
        rep=repartition(list(ev[-1][3:]), COMPTES), COMPTES=COMPTES,
        max_cat=max([v for _, v in r["categories"]] or [1]), dernieres=sorted(
            c.operations(), key=lambda o: (o["date"] or date.min, o["ligne"]), reverse=True)[:8])


def contexte_formulaire(c):
    return {"comptes": COMPTES, "categories": c.categories(), "annee": c.annee(),
            "prevu_manuel": not c.prevu_calcule(), "col_prevu": c.col_prevu}


@app.get("/operations")
def operations():
    c = ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    q, qui, mois = request.args.get("q", "").strip().lower(), request.args.get("qui", "tout"), request.args.get("mois", "0")
    mois = int(mois) if mois.isdigit() else 0
    ops = [o for o in c.operations()
           if (qui == "tout" or (qui == "maman") == o["maman"]) and (not mois or o["mois"] == mois)
           and (not q or q in f"{o['libelle']} {o['categorie']} {o['compte']} {o['remarque']} {abs(o['montant']):.2f}".lower()
                .replace(".", ","))]
    ops.sort(key=lambda o: (o["date"] or date.min, o["ligne"]), reverse=True)
    an = c.annee()
    v = session.pop("brouillon", None) or {"date": (date.today() if date.today().year == an else date(an, 1, 1)).isoformat(),
                                           "compte": COMPTES[0], "sens": "depense"}
    return render_template("operations.html", ops=ops, total=sum(o["montant"] for o in ops), q=q, qui=qui,
                           mois_choisi=mois, MOIS=MOIS, v=v, **contexte_formulaire(c))


@app.post("/operations")
def ajouter():
    c = ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    try:
        op = lire_operation(request.form, c.annee(), not c.prevu_calcule())
        c.ajouter(op)
        c.enregistrer(SAUVEGARDES)
        flash(f"Ajouté : {op['libelle']} ({eur(op['montant'])}).", "ok")
    except ErreurClasseur as e:
        flash(str(e), "erreur")
        session["brouillon"] = request.form.to_dict()  # on ne perd pas ce qui a été tapé
    return redirect(url_for("operations"))


@app.post("/virements")
def ajouter_virement():
    c = ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    try:
        v = lire_virement(request.form, c.annee())
        c.ajouter_virement(v)
        c.enregistrer(SAUVEGARDES)
        flash(f"Virement ajouté : {eur(v['montant'])} de {v['de']} vers {v['vers']}.", "ok")
    except ErreurClasseur as e:
        flash(str(e), "erreur")
    return redirect(url_for("operations") + "#virement")


def trouver(c, ligne):
    op = next((o for o in c.operations() if o["ligne"] == ligne), None)
    if not op:
        abort(404, "Cette opération n'existe plus.")
    return op


@app.route("/operations/<int:ligne>", methods=["GET", "POST"])
def modifier(ligne):
    c = ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    ancienne = trouver(c, ligne)
    if request.method == "POST":
        # Si le fichier a changé entre-temps (Excel, autre onglet), on ne touche pas à une autre ligne.
        if request.form.get("empreinte") != empreinte(ancienne):
            flash("Le fichier a changé depuis l'ouverture de cette page : rien n'a été modifié.", "erreur")
            return redirect(url_for("operations"))
        try:
            if request.form.get("action") == "supprimer":
                autre = c.partenaire(ligne) if ancienne["virement"] else None
                for r in sorted([ligne] + ([autre] if autre else []), reverse=True):  # du bas vers le haut
                    c.supprimer(r)
                c.enregistrer(SAUVEGARDES)
                flash(f"Supprimé : {ancienne['libelle']} ({eur(ancienne['montant'])})" + (" et l'autre ligne du virement." if autre else "."), "ok")
            elif ancienne["virement"]:
                raise ErreurClasseur("Un virement entre tes comptes ne se modifie pas : supprime-le puis recrée-le.")
            else:
                op = lire_operation(request.form, c.annee(), not c.prevu_calcule())
                c.modifier(ligne, op)
                c.enregistrer(SAUVEGARDES)
                flash(f"Modifié : {op['libelle']}.", "ok")
            return redirect(url_for("operations"))
        except ErreurClasseur as e:
            flash(str(e), "erreur")
    v = request.form.to_dict() if request.method == "POST" else {
        "date": ancienne["date"].isoformat() if ancienne["date"] else "", "compte": ancienne["compte"],
        "libelle": ancienne["libelle"], "categorie": "" if ancienne["categorie"] == "Sans catégorie" else ancienne["categorie"],
        "sens": "rentree" if ancienne["montant"] > 0 else "depense", "montant": f"{abs(ancienne['montant']):.2f}".replace(".", ","),
        "remarque": ancienne["remarque"], "maman": "on" if ancienne["maman"] else "", "prevu": ancienne["prevu_saisi"] or "Non"}
    return render_template("modifier.html", op=ancienne, v=v, empreinte=empreinte(ancienne),
                           autre=c.partenaire(ligne) if ancienne["virement"] else None, **contexte_formulaire(c))


def empreinte(o):
    return f"{o['date']}|{o['libelle']}|{o['montant']}"


@app.route("/fichier", methods=["GET", "POST"])
def fichier():
    if request.method == "POST":
        try:
            envoi = request.files.get("envoi")
            if envoi and envoi.filename:
                nom = secure_filename(envoi.filename) or "plan.xlsx"
                if not nom.lower().endswith(".xlsx"):
                    raise ErreurClasseur("Choisis un fichier .xlsx.")
                FICHIERS.mkdir(exist_ok=True)
                cible = FICHIERS / nom
                envoi.save(cible)
                choisir_fichier(cible)
                flash(f"Fichier chargé : {nom}. C'est une copie : ton fichier d'origine n'est pas modifié.", "ok")
            else:
                chemin = Path(request.form.get("chemin", "").strip().strip('"'))
                if chemin.suffix.lower() != ".xlsx":
                    raise ErreurClasseur("Indique le chemin complet d'un fichier .xlsx.")
                choisir_fichier(chemin)
                flash(f"Fichier ouvert : {chemin.name}.", "ok")
            return redirect(url_for("accueil"))
        except ErreurClasseur as e:
            flash(str(e), "erreur")
    actuel = fichier_actuel()
    nb = len(list(SAUVEGARDES.glob(f"{actuel.stem} *.xlsx"))) if SAUVEGARDES.exists() else 0
    return render_template("fichier.html", chemin=actuel, existe=actuel.is_file(), nb_sauvegardes=nb)


@app.get("/fichier/telecharger")
def telecharger():
    f = fichier_actuel()
    if not f.is_file():
        abort(404)
    return send_file(f, as_attachment=True, download_name=f.name)


@app.post("/reglages/proche")
def regler_proche():
    nom = " ".join((request.form.get("proche") or "").split())[:40]
    ecrire_config(proche=nom)
    flash(f"L'argent mis à part sera affiché « pour {nom or 'un proche'} ».", "ok")
    return redirect(url_for("fichier"))


# ---------- Banques : Enable Banking et relevés ----------
def retour_banque():
    # Enable Banking n'accepte que https : la banque renvoie vers une page qui ne s'ouvre pas, dont on colle l'adresse ici.
    return f"https://127.0.0.1:{PORT}/banques/retour"


@app.get("/banques")
def page_banques():
    c = ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    etat = banques.charger(BANQUES)
    return render_template("banques.html", etat=etat, comptes=COMPTES, categories=c.categories(), annee=c.annee(),
                           cle_ok=banques.cle_enregistree(BANQUES), cle_ouverte=bool(CLE["pem"]), retour=retour_banque())


def action_banque(fonction):
    """Lance une action sur la page Banques ; une erreur s'affiche sans rien perdre de l'état."""
    try:
        if message := fonction():
            flash(message, "ok")
    except (banques.ErreurBanque, ErreurClasseur) as e:
        flash(str(e), "erreur")
    return redirect(url_for("page_banques"))


@app.post("/banques/reglages")
def banques_reglages():
    def faire():
        etat = banques.charger(BANQUES)
        etat["app_id"] = (request.form.get("app_id") or "").strip()[:64]
        envoi = request.files.get("cle")
        if envoi and envoi.filename:
            mdp = request.form.get("mot_de_passe", "")
            chiffree = banques.chiffrer_cle(envoi.read(16 * 1024), mdp)
            BANQUES.mkdir(exist_ok=True)
            (BANQUES / "cle.pem").write_bytes(chiffree)
            CLE["pem"] = banques.ouvrir_cle(BANQUES, mdp)
        banques.enregistrer(BANQUES, etat)
        return "Réglages Enable Banking enregistrés."
    return action_banque(faire)


@app.post("/banques/deverrouiller")
def banques_deverrouiller():
    def faire():
        CLE["pem"] = banques.ouvrir_cle(BANQUES, request.form.get("mot_de_passe", ""))
        return "Clé déverrouillée jusqu'à l'arrêt de Trésora."
    return action_banque(faire)


@app.post("/banques/liste")
def banques_liste():
    def faire():
        etat = banques.charger(BANQUES)
        etat["liste"] = banques.liste_banques(etat["app_id"], CLE["pem"])
        banques.enregistrer(BANQUES, etat)
        return f"{len(etat['liste'])} banques trouvées."
    return action_banque(faire)


@app.post("/banques/relier")
def banques_relier():
    etat = banques.charger(BANQUES)
    nom = request.form.get("banque", "")
    if nom not in etat["liste"]:
        flash("Choisis une banque dans la liste.", "erreur")
        return redirect(url_for("page_banques"))
    session["banque_etat"] = secrets.token_urlsafe(16)  # vérifié au retour : la réponse vient bien de cette demande
    try:
        url = banques.demarrer(etat["app_id"], CLE["pem"], nom, "FR", session["banque_etat"],
                               retour_banque(), etat["liste"][nom])
    except banques.ErreurBanque as e:
        flash(str(e), "erreur")
        return redirect(url_for("page_banques"))
    return redirect(url)


@app.get("/banques/retour")
def banques_retour():
    return finir_liaison(request.args)


@app.post("/banques/coller")
def banques_coller():
    adresse = (request.form.get("adresse") or "").strip()
    return finir_liaison(dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(adresse).query)))


def finir_liaison(args):
    def faire():
        if args.get("error"):
            raise banques.ErreurBanque(f"La banque n'a pas donné l'accès : {args.get('error_description') or args['error']}.")
        attendu = session.get("banque_etat")
        if not attendu or args.get("state") != attendu or not args.get("code"):
            raise banques.ErreurBanque("Adresse de retour inattendue : colle l'adresse complète, ou relance « Relier ».")
        session.pop("banque_etat")
        etat = banques.charger(BANQUES)
        nouveaux = banques.ouvrir_session(etat["app_id"], CLE["pem"], args["code"])
        for uid, cpt in nouveaux.items():  # même compte relié à nouveau : on garde son compte du plan
            ancien = next((k for k, v in etat["comptes"].items() if (v["banque"], v["nom"], v["fin"]) == (cpt["banque"], cpt["nom"], cpt["fin"])), None)
            if ancien:
                cpt |= {"plan": etat["comptes"].pop(ancien)["plan"]}
            etat["comptes"][uid] = cpt
        banques.enregistrer(BANQUES, etat)
        return f"{len(nouveaux)} compte{'s' if len(nouveaux) > 1 else ''} relié{'s' if len(nouveaux) > 1 else ''}. Choisis leur compte dans le plan, puis synchronise."
    return action_banque(faire)


def lire_correspondance(etat):
    for uid, cpt in etat["comptes"].items():
        if f"plan_{uid}" in request.form:
            choix = request.form[f"plan_{uid}"]
            cpt["plan"] = choix if choix in COMPTES else ""


@app.post("/banques/comptes")
def banques_comptes():
    def faire():
        etat = banques.charger(BANQUES)
        lire_correspondance(etat)
        banques.enregistrer(BANQUES, etat)
        return "Correspondance des comptes enregistrée."
    return action_banque(faire)


@app.post("/banques/oublier/<uid>")
def banques_oublier(uid):
    def faire():
        etat = banques.charger(BANQUES)
        cpt = etat["comptes"].pop(uid, None)
        banques.enregistrer(BANQUES, etat)
        return f"{cpt['nom']} n'est plus relié à Trésora." if cpt else None
    return action_banque(faire)


@app.post("/banques/synchroniser")
def banques_synchroniser():
    def faire():
        c = Classeur(fichier_actuel())
        an, etat, cle = c.annee(), banques.charger(BANQUES), CLE["pem"]
        lire_correspondance(etat)  # le choix fait dans la liste compte, même sans « Enregistrer la correspondance »
        banques.enregistrer(BANQUES, etat)
        relies = {uid: cpt for uid, cpt in etat["comptes"].items() if cpt["plan"]}
        if not relies:
            raise banques.ErreurBanque("Choisis d'abord, pour chaque compte relié, son compte dans le plan.")
        candidats = []
        for uid, cpt in relies.items():
            # 1re synchro : toute l'année ; si la banque refuse, 89 jours (limite fréquente sans nouvelle validation)
            debut = max(date(an, 1, 1), date.fromisoformat(cpt["depuis"])) if cpt["depuis"] else date(an, 1, 1)
            try:
                trouvees = banques.transactions(etat["app_id"], cle, uid, debut)
            except banques.PeriodeRefusee:
                trouvees = banques.transactions(etat["app_id"], cle, uid, max(debut, date.today() - timedelta(days=89)))
            historique = {h["cle"]: h for h in cpt.get("historique", [])}  # débité, gardé en local pour comparer plan et banque
            for t in trouvees:
                if o := banques.depuis_banque(t, uid, cpt["plan"]):
                    candidats.append(o)
                    if not o.get("attente"):
                        historique[o["cle"]] = {k: o[k] for k in ("cle", "date", "montant", "libelle")}
            cpt["historique"] = sorted(historique.values(), key=lambda h: h["date"])
            cpt["solde"] = banques.solde(etat["app_id"], cle, uid)
            cpt["depuis"] = (date.today() - timedelta(days=7)).isoformat()  # les opérations passées en retard sont rattrapées
        candidats, attente, debitees, disparues = banques.suivre_attente(etat, candidats, {c["plan"] for c in relies.values()})
        ajoutes, deja, hors = banques.trier(candidats, etat, c.operations(), an)
        banques.enregistrer(BANQUES, etat)
        s = lambda n: "s" if n > 1 else ""  # noqa: E731
        return (f"Synchro faite : {ajoutes} nouvelle{s(ajoutes)} à valider, {deja} déjà dans le plan"
                + (f", {attente} en attente de débit" if attente else "")
                + (f", {debitees} débitée{s(debitees)} depuis" if debitees else "")
                + (f", {disparues} paiement{s(disparues)} temporaire{s(disparues)} levé{s(disparues)}" if disparues else "") + ".")
    return action_banque(faire)


@app.post("/banques/attente")
def banques_attente():
    """Opérations en attente : « débitée » les passe à valider, « supprimer » les oublie (paiement temporaire)."""
    def faire():
        etat = banques.charger(BANQUES)
        choisies = set(request.form.getlist("attente"))
        lot = [p for p in etat["attente_debit"] if p["cle"] in choisies]
        if not lot:
            raise banques.ErreurBanque("Coche au moins une opération en attente.")
        etat["attente_debit"] = [p for p in etat["attente_debit"] if p["cle"] not in choisies]
        n, s = len(lot), "s" if len(lot) > 1 else ""
        if request.form.get("action") == "debitee":
            ops = c.operations() if (c := ouvrir()) else []
            for p in lot:
                propre = {k: v for k, v in p.items() if k not in ("attente", "disparue")}
                etat["a_valider"].append(propre | {"venait_attente": True, "categorie": banques.deviner_livret(p["libelle"], p["compte"])
                                                   or banques.deviner_categorie(p["libelle"], ops)})
            message = f"{n} opération{s} passée{s} en débitée{s} : à valider ci-dessous."
        else:
            message = f"{n} opération{s} en attente supprimée{s}."
        etat["vus"] += [p["cle"] for p in lot]
        banques.enregistrer(BANQUES, etat)
        return message
    return action_banque(faire)


@app.post("/banques/releve")
def banques_releve():
    def faire():
        envoi, compte = request.files.get("releve"), request.form.get("compte")
        if not envoi or not envoi.filename:
            raise banques.ErreurBanque("Choisis le fichier du relevé.")
        if compte not in COMPTES:
            raise banques.ErreurBanque("Choisis le compte du plan concerné par ce relevé.")
        c = Classeur(fichier_actuel())
        etat = banques.charger(BANQUES)
        ajoutes, deja, hors = banques.trier(banques.lire_releve(envoi.filename, envoi.read(), compte), etat, c.operations(), c.annee())
        banques.enregistrer(BANQUES, etat)
        return (f"Relevé lu : {ajoutes} nouvelle{'s' if ajoutes > 1 else ''} à valider, {deja} déjà dans le plan"
                + (f", {hors} hors de {c.annee()} ignorée{'s' if hors > 1 else ''}." if hors else "."))
    return action_banque(faire)


@app.post("/banques/valider")
def banques_valider():
    def faire():
        etat = banques.charger(BANQUES)
        choisies = set(request.form.getlist("choix"))
        lot = [a for a in etat["a_valider"] if a["cle"] in choisies]
        if not lot:
            raise banques.ErreurBanque("Coche au moins une opération.")
        if request.form.get("action") == "ajouter":
            c = Classeur(fichier_actuel())
            cats = set(c.categories())
            for a in lot:
                d = date.fromisoformat(a["date"])
                cat = request.form.get(f"categorie_{a['cle']}", "")
                if d.year != c.annee() or a["compte"] not in COMPTES:
                    raise banques.ErreurBanque(f"« {a['libelle']} » ne va pas dans ce plan (année ou compte différent).")
                autre = cat.removeprefix("virement:")
                if cat.startswith("virement:") and autre in COMPTES and autre != a["compte"]:
                    # virement avec un compte non relié (livret) : 2 lignes, et le solde du livret suit
                    de, vers = (autre, a["compte"]) if a["montant"] > 0 else (a["compte"], autre)
                    c.ajouter_virement({"date": d, "de": de, "vers": vers, "montant": abs(a["montant"]), "remarque": a["libelle"]})
                    continue
                c.ajouter({"date": d, "compte": a["compte"], "libelle": a["libelle"], "categorie": cat if cat in cats else "",
                           "montant": a["montant"], "remarque": "", "maman": request.form.get(f"proche_{a['cle']}") == "on"})
            c.enregistrer(SAUVEGARDES)  # Excel d'abord : si l'écriture échoue, les opérations restent à valider
            message = f"{len(lot)} opération{'s' if len(lot) > 1 else ''} ajoutée{'s' if len(lot) > 1 else ''} au plan."
        else:
            message = f"{len(lot)} opération{'s' if len(lot) > 1 else ''} ignorée{'s' if len(lot) > 1 else ''}."
        etat["a_valider"] = [a for a in etat["a_valider"] if a["cle"] not in choisies]
        etat["vus"] += [a["cle"] for a in lot]
        etat["attente_validee"] += [a for a in lot if a.get("venait_attente")]  # sa version débitée sera reconnue
        banques.enregistrer(BANQUES, etat)
        return message
    return action_banque(faire)
