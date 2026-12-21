from datetime import date
from flask import redirect
from flask import render_template
from flask import request
from flask import session
from flask import url_for

from tresora import classeur
from tresora.classeur import COMPTES
from tresora.classeur import MOIS
import tresora.app as appli


@appli.app.get("/operations")
def operations():
    c = appli.ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    q, qui, mois = request.args.get("q", "").strip().lower(), request.args.get("qui", "tout"), request.args.get("mois", "0")
    mois = int(mois) if mois.isdigit() else 0
    ops = [o for o in classeur.operations(c)
           if (qui == "tout" or (qui == "maman") == o["maman"]) and (not mois or o["mois"] == mois)
           and (not q or q in f"{o['libelle']} {o['categorie']} {o['compte']} {o['remarque']} {abs(o['montant']):.2f}".lower()
                .replace(".", ","))]
    ops.sort(key=lambda o: (o["date"] or date.min, o["ligne"]), reverse=True)
    an = classeur.annee(c)
    v = session.pop("brouillon", None) or {"date": (date.today() if date.today().year == an else date(an, 1, 1)).isoformat(),
                                           "compte": COMPTES[0], "sens": "depense"}
    return render_template("operations.html", ops=ops, total=sum(o["montant"] for o in ops), q=q, qui=qui,
                           mois_choisi=mois, MOIS=MOIS, v=v, **appli.contexte_formulaire(c))
