from flask import flash
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for

from tresora import classeur
from tresora.classeur import ErreurClasseur
from tresora.classeur import lire_operation
import tresora.app as appli


@appli.app.route("/operations/<int:ligne>", methods=["GET", "POST"])
def modifier(ligne):
    c = appli.ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    ancienne = appli.trouver(c, ligne)
    if request.method == "POST":
        # Si le fichier a changé entre-temps (Excel, autre onglet), on ne touche pas à une autre ligne.
        if request.form.get("empreinte") != appli.empreinte(ancienne):
            flash("Le fichier a changé depuis l'ouverture de cette page : rien n'a été modifié.", "erreur")
            return redirect(url_for("operations"))
        try:
            if request.form.get("action") == "supprimer":
                autre = classeur.partenaire(c, ligne) if ancienne["virement"] else None
                for r in sorted([ligne] + ([autre] if autre else []), reverse=True):  # du bas vers le haut
                    classeur.supprimer(c, r)
                classeur.enregistrer(c, appli.SAUVEGARDES)
                flash(f"Supprimé : {ancienne['libelle']} ({appli.eur(ancienne['montant'])})" + (" et l'autre ligne du virement." if autre else "."), "ok")
            elif ancienne["virement"]:
                raise ErreurClasseur("Un virement entre tes comptes ne se modifie pas : supprime-le puis recrée-le.")
            else:
                op = lire_operation(request.form, classeur.annee(c), not classeur.prevu_calcule(c))
                classeur.modifier(c, ligne, op)
                classeur.enregistrer(c, appli.SAUVEGARDES)
                flash(f"Modifié : {op['libelle']}.", "ok")
            return redirect(url_for("operations"))
        except ErreurClasseur as e:
            flash(str(e), "erreur")
    v = request.form.to_dict() if request.method == "POST" else {
        "date": ancienne["date"].isoformat() if ancienne["date"] else "", "compte": ancienne["compte"],
        "libelle": ancienne["libelle"], "categorie": "" if ancienne["categorie"] == "Sans catégorie" else ancienne["categorie"],
        "sens": "rentree" if ancienne["montant"] > 0 else "depense", "montant": f"{abs(ancienne['montant']):.2f}".replace(".", ","),
        "remarque": ancienne["remarque"], "maman": "on" if ancienne["maman"] else "", "prevu": ancienne["prevu_saisi"] or "Non"}
    return render_template("modifier.html", op=ancienne, v=v, empreinte=appli.empreinte(ancienne),
                           autre=classeur.partenaire(c, ligne) if ancienne["virement"] else None, **appli.contexte_formulaire(c))
