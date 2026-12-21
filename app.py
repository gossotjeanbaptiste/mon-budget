"""Appli web locale « Mon budget » : lit et modifie ton plan financier Excel."""
import json
import math
import os
import secrets
import webbrowser
from datetime import date, timedelta
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, send_file, session, url_for
from werkzeug.utils import secure_filename

from classeur import COMPTES, MOIS, Classeur, ErreurClasseur, lire_operation, lire_virement

ICI = Path(__file__).resolve().parent
CONFIG = ICI / "config.json"
SAUVEGARDES = ICI / "sauvegardes"
FICHIERS = ICI / "fichiers"
PORT = 8765


def par_defaut():
    """Le plan de l'année en cours, à côté de l'appli puis dans le dossier parent (le premier qui existe)."""
    nom = f"Plan Financier Janvier decembre {date.today().year}.xlsx"
    return next((d / nom for d in (ICI, ICI.parent) if (d / nom).is_file()), ICI / nom)

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)  # nouveau à chaque lancement : rien à garder secret sur le disque
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


def fichier_actuel():
    if CONFIG.exists():
        try:
            choisi = Path(json.loads(CONFIG.read_text(encoding="utf-8"))["fichier"])
            if choisi.is_file():  # un chemin venu d'un autre PC (E:\...) ne doit pas masquer le plan trouvé ici
                return choisi
        except (ValueError, KeyError):
            pass
    return par_defaut()


def choisir_fichier(chemin):
    Classeur(chemin)  # refuse un fichier illisible avant de l'enregistrer comme fichier courant
    CONFIG.write_text(json.dumps({"fichier": str(chemin)}, ensure_ascii=False), encoding="utf-8")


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


@app.context_processor
def commun():
    return {"csrf": session.get("csrf"), "nom_fichier": fichier_actuel().name, "eur": eur}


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


if __name__ == "__main__":
    if os.environ.get("BUDGET_SANS_NAVIGATEUR") != "1":
        webbrowser.open(f"http://127.0.0.1:{PORT}")
    app.run(host="127.0.0.1", port=PORT)  # 127.0.0.1 : visible seulement depuis ton PC
