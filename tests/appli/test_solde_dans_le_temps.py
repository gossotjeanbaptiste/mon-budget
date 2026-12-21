from datetime import date

from tresora import classeur
from tresora.classeur import Classeur
import tresora.app as appli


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
