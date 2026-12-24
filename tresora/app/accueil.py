from datetime import date
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for

from tresora import classeur
from tresora.classeur import COMPTES
import tresora.app as appli


@appli.app.get("/")
def accueil():
    c = appli.ouvrir()
    if not c:
        return redirect(url_for("fichier"))
    r = classeur.resume(c, appli.departs(c))
    ev, an = r["evolution"], r["annee"]
    periode = request.args.get("p") if request.args.get("p") in appli.PERIODES else "an"
    fins = appli.fins_de_mois(ev, an)
    return render_template(
        "index.html", r=r, g=appli.graphique(r["mois"]), v=appli.variations(fins), fins=fins, periode=periode, PERIODES=appli.PERIODES,
        s=appli.courbe(ev, an, W=900, H=300, periode=periode),
        comptes=[appli.courbe(ev, an, cols=(3 + i,), W=160, H=44, periode=periode, axes=False) for i in range(len(COMPTES))],
        rep=appli.repartition(list(ev[-1][3:]), COMPTES), COMPTES=COMPTES,
        max_cat=max([v for _, v in r["categories"]] or [1]), dernieres=sorted(
            classeur.operations(c), key=lambda o: (o["date"] or date.min, o["ligne"]), reverse=True)[:8])
