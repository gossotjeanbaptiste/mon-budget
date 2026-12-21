"""Lecture, calculs et modification du plan financier Excel (fichiers 2026 et 2027)."""
import ast
import copy
import operator
import os
import re
import shutil
import tempfile
import warnings
from datetime import date, datetime
from pathlib import Path

import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation

warnings.filterwarnings("ignore", module="openpyxl")

TABLE = "TabOperations"
# Virement d'un de mes comptes à un autre : 2 lignes (sortie + entrée), « À exclure ? » = Oui,
# pour qu'il ne compte ni comme dépense ni comme rentrée, dans Excel comme dans l'appli.
VIREMENT = "Virement entre mes comptes"
FEUILLE = "Opérations"
MINIMUMS = 30.0  # 20 € livret jeune + 10 € Livret A
COMPTES = ["Compte courant", "Livret jeune", "Livret A"]
MOIS = ["Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août",
        "Septembre", "Octobre", "Novembre", "Décembre"]


class ErreurClasseur(Exception):
    """Message lisible à afficher tel quel à l'utilisateur."""


# ---------- petites valeurs ----------
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.USub: operator.neg, ast.UAdd: operator.pos}


def _arith(expr):
    """Évalue sans risque une formule simple comme =70*12 ou =15+20."""
    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        raise ValueError
    return float(ev(ast.parse(expr, mode="eval")))


def nombre(v):
    if v is None or v == "":
        return 0.0
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", ".").replace(" ", ""))
    except ValueError:
        return 0.0


def oui(v):
    return str(v or "").strip().lower() == "oui"


class Classeur:
    def __init__(self, chemin):
        self.chemin = Path(chemin)
        if not self.chemin.is_file():
            raise ErreurClasseur(f"Le fichier « {self.chemin} » est introuvable.")
        try:
            self.wb = openpyxl.load_workbook(self.chemin)
            self.cache = openpyxl.load_workbook(self.chemin, data_only=True)
        except Exception as e:  # fichier abîmé ou pas un xlsx
            raise ErreurClasseur("Ce fichier n'est pas un classeur Excel lisible.") from e
        if FEUILLE not in self.wb.sheetnames or TABLE not in self.wb[FEUILLE].tables:
            raise ErreurClasseur("Ce fichier n'a pas de tableau d'opérations : ouvre ton plan financier 2026 ou 2027.")
        self.ws = self.wb[FEUILLE]
        self.table = self.ws.tables[TABLE]
        if not self.table.ref.startswith("A"):
            raise ErreurClasseur("Le tableau des opérations doit commencer en colonne A.")
        self.entetes = [c.name for c in self.table.tableColumns]
        self.col = {nom: i + 1 for i, nom in enumerate(self.entetes)}
        self.plan = next((n for n in self.wb.sheetnames if re.fullmatch(r"Plan \d{4}", n)), None)
        self.col_prevu = "Prévu ?" if "Prévu ?" in self.col else "Dans le plan ?"

    # ---------- lecture ----------
    def valeur(self, feuille, cellule, prof=0):
        """Valeur d'une cellule : nombre, formule simple, renvoi vers une autre cellule, sinon valeur calculée par Excel."""
        v = self.wb[feuille][cellule].value
        if isinstance(v, str) and v.startswith("=") and prof < 10:
            ref = re.fullmatch(r"=(?:'?([^'!]+)'?!)?\$?([A-Z]+)\$?(\d+)", v.strip())
            if ref:
                return self.valeur(ref.group(1) or feuille, ref.group(2) + ref.group(3), prof + 1)
            try:
                return _arith(v[1:])
            except (ValueError, SyntaxError, ZeroDivisionError):
                return nombre(self.cache[feuille][cellule].value)
        return nombre(v)

    def _lignes_table(self, ws, nom):
        t = ws.tables[nom]
        (c0, r0), (c1, r1) = [openpyxl.utils.cell.coordinate_from_string(x) for x in t.ref.split(":")]
        c0, c1 = openpyxl.utils.column_index_from_string(c0), openpyxl.utils.column_index_from_string(c1)
        tetes = [ws.cell(r0, c).value for c in range(c0, c1 + 1)]
        return [(r, {h: ws.cell(r, c0 + i) for i, h in enumerate(tetes)}) for r in range(r0 + 1, r1 + 1)]

    @property
    def bornes(self):
        (_, r0), (_, r1) = [openpyxl.utils.cell.coordinate_from_string(x) for x in self.table.ref.split(":")]
        return r0, r1

    def operations(self):
        ops = []
        for r, c in self._lignes_table(self.ws, TABLE):
            d = c["Date"].value
            entree, sortie = nombre(c["Rentrée (€)"].value), nombre(c["Dépense (€)"].value)
            if not isinstance(d, datetime) and not (entree or sortie):
                continue  # ligne vide
            d = d.date() if isinstance(d, datetime) else None
            ops.append({
                "ligne": r, "date": d, "mois": d.month if d else 0, "compte": c["Compte"].value or "",
                "libelle": str(c["Libellé"].value or ""), "categorie": c["Catégorie"].value or "Sans catégorie",
                "montant": round(entree - sortie, 2), "remarque": c["Remarque"].value or "",
                "maman": oui(c["À exclure ?"].value) and c["Catégorie"].value != VIREMENT,
                "virement": c["Catégorie"].value == VIREMENT, "prevu_saisi": c[self.col_prevu].value,
            })
        return ops

    def categories(self):
        ws = self.wb["Par catégorie"]
        out = []
        for r in range(2, ws.max_row + 1):
            v = ws.cell(r, 1).value
            if v == "Total":
                break
            if v not in (None, "Sans catégorie"):
                out.append(str(v))
        return out

    def annee(self):
        if self.plan:
            return int(self.plan[5:])
        dates = [o["date"].year for o in self.operations() if o["date"]]
        return max(set(dates), key=dates.count) if dates else date.today().year

    def _prevus(self):
        """Lignes de rentrées et de charges prévues (fichier 2027 seulement)."""
        if not self.plan:
            return [], []
        ws = self.wb[self.plan]
        rentrees = [{"nom": str(c["Raison"].value), "prevu": self.valeur(self.plan, c["Prévu sur l'année"].coordinate)}
                    for _, c in self._lignes_table(ws, "TabRentrees") if c["Raison"].value]
        charges = [{"nom": str(c["Quoi payer"].value),
                    "prevu": round(self.valeur(self.plan, c["Montant par mois"].coordinate)
                                   * self.valeur(self.plan, c["Nombre de mois"].coordinate), 2)}
                   for _, c in self._lignes_table(ws, "TabCharges") if c["Quoi payer"].value]
        return rentrees, charges

    def resume(self):
        ops = self.operations()
        miens = [o for o in ops if not o["maman"] and not o["virement"]]
        syn = "Synthèse"
        if self.plan:
            depart = self._lignes_table(self.wb[self.plan], "TabDepart")
            soldes = [self.valeur(self.plan, c["Montant"].coordinate) for _, c in depart]
            total_debut, maman_debut = sum(soldes[:3]), soldes[3] if len(soldes) > 3 else 0.0
        else:
            total_debut, maman_debut = self.valeur(syn, "E2"), 0.0
        moi = round(total_debut - MINIMUMS - maman_debut + sum(o["montant"] for o in miens), 2)

        # Solde de départ de chaque compte : donné en 2027 ; en 2026, retrouvé à partir des soldes
        # en banque recopiés dans Synthèse, moins les opérations déjà débitées de l'année.
        attente = lambda o: "attente de débit" in o["remarque"].lower()  # noqa: E731
        if self.plan:
            noms = [str(next(iter(c.values())).value or "") for _, c in depart]
            dep = {k: sum(v for n, v in zip(noms, soldes) if n.startswith(k)) for k in COMPTES}
        else:
            banque_cpt = dict(zip(["Livret jeune", "Compte courant", "Livret A"], (self.valeur(syn, f"E{r}") for r in (18, 19, 20))))
            dep = {k: banque_cpt[k] - sum(o["montant"] for o in ops if o["compte"] == k and not attente(o)) for k in COMPTES}

        # Soldes jour par jour (après les opérations du jour) :
        # (date, à moi, total sur mes comptes, puis un solde par compte dans l'ordre de COMPTES).
        m, t, cpt = total_debut - MINIMUMS - maman_debut, total_debut, dict(dep)
        point = lambda d: (d, round(m, 2), round(t, 2), *(round(cpt[k], 2) for k in COMPTES))  # noqa: E731
        evolution = [point(date(self.annee(), 1, 1))]
        for o in sorted((o for o in ops if o["date"]), key=lambda o: o["date"]):
            t += o["montant"]
            m += 0 if o["maman"] or o["virement"] else o["montant"]
            if o["compte"] in cpt:
                cpt[o["compte"]] += o["montant"]
            if len(evolution) > 1 and evolution[-1][0] == o["date"]:
                evolution.pop()
            evolution.append(point(o["date"]))
        total = round(total_debut + sum(o["montant"] for o in ops), 2)

        def lie(nom, o):
            return nom.lower() in o["libelle"].lower()

        rentrees, charges = self._prevus()
        for x in rentrees:
            x["fait"] = round(sum(o["montant"] for o in miens if o["montant"] > 0 and lie(x["nom"], o)), 2)
        for x in charges:
            x["fait"] = round(-sum(o["montant"] for o in miens if o["montant"] < 0 and lie(x["nom"], o)), 2)
        a_recevoir = sum(max(0, round(x["prevu"] - x["fait"], 2)) for x in rentrees)
        a_payer = sum(max(0, round(x["prevu"] - x["fait"], 2)) for x in charges)

        en_attente = -sum(o["montant"] for o in ops if attente(o))
        banque = round(sum(self.valeur(syn, f"E{r}") for r in (18, 19, 20)) - en_attente, 2)

        mois = [{"nom": MOIS[i], "entree": 0.0, "sortie": 0.0} for i in range(12)]
        cats = {}
        for o in miens:
            if o["mois"]:
                mois[o["mois"] - 1]["entree" if o["montant"] > 0 else "sortie"] += abs(o["montant"])
            if o["montant"] < 0:
                cats[o["categorie"]] = cats.get(o["categorie"], 0) - o["montant"]
        return {
            "annee": self.annee(), "moi": moi, "maman": round(total - MINIMUMS - moi, 2), "total": total,
            "fin": round(moi + a_recevoir - a_payer, 2) if self.plan else None,
            "banque": banque, "ecart": round(banque - total, 2),
            "mois": mois, "categories": sorted(cats.items(), key=lambda kv: -kv[1]),
            "rentrees": rentrees, "charges": charges, "nb_ops": len(ops), "evolution": evolution,
        }

    # ---------- écriture ----------
    def prevu_calcule(self):
        """En 2027, « Prévu ? » se calcule tout seul ; en 2026 il se choisit à la main."""
        r0, _ = self.bornes
        v = self.ws.cell(r0 + 1, self.col[self.col_prevu]).value
        return isinstance(v, str) and v.startswith("=")

    def _ecrire(self, r, op):
        def w(nom, v):
            cellule = self.ws.cell(r, self.col[nom])
            cellule.value = v  # ws.cell(r, c, None) laisserait l'ancienne valeur : une remarque effacée doit l'être vraiment
            return cellule
        w("Date", datetime.combine(op["date"], datetime.min.time())).number_format = "dd/mm/yyyy"
        w("Compte", op["compte"])
        w("Libellé", op["libelle"])
        w("Catégorie", op["categorie"] or None)
        w("Rentrée (€)", op["montant"] if op["montant"] > 0 else None)
        w("Dépense (€)", -op["montant"] if op["montant"] < 0 else None)
        w("Remarque", op["remarque"] or None)
        w("À exclure ?", "Oui" if op["maman"] or op["categorie"] == VIREMENT else None)
        if not self.prevu_calcule():
            w(self.col_prevu, op.get("prevu_saisi") or "Non")

    def _ligne_vide(self, r):
        return all(self.ws.cell(r, self.col[n]).value in (None, "") for n in ("Date", "Libellé", "Rentrée (€)", "Dépense (€)"))

    def ajouter(self, op):
        r0, r1 = self.bornes
        if r1 == r0 + 1 and self._ligne_vide(r1):
            r = r1  # le tableau neuf a une seule ligne vide : on la remplit
        else:
            r = r1 + 1
            for c in range(1, len(self.entetes) + 1):
                src, dst = self.ws.cell(r1, c), self.ws.cell(r, c)
                dst._style = copy.copy(src._style)
                if isinstance(src.value, str) and src.value.startswith("="):
                    dst.value = src.value  # formules de tableau : pas de numéro de ligne dedans
            self._redimensionner(r)
        self._ecrire(r, op)
        return r

    def ajouter_virement(self, v):
        """Un virement = une sortie sur le compte de départ + une entrée sur le compte d'arrivée, le même jour."""
        base = {"date": v["date"], "categorie": VIREMENT, "remarque": v["remarque"], "maman": False, "prevu_saisi": "Non"}
        self.ajouter({**base, "compte": v["de"], "libelle": f"Virement vers {v['vers']}", "montant": -v["montant"]})
        self.ajouter({**base, "compte": v["vers"], "libelle": f"Virement depuis {v['de']}", "montant": v["montant"]})

    def partenaire(self, r):
        """L'autre ligne d'un virement (même jour, montant opposé), la plus proche dans le tableau ; None sinon."""
        ops = self.operations()
        o = next((o for o in ops if o["ligne"] == r), None)
        if not o or not o["virement"]:
            return None
        autres = [x for x in ops if x["virement"] and x["ligne"] != r and x["date"] == o["date"] and x["montant"] == -o["montant"]]
        return min(autres, key=lambda x: abs(x["ligne"] - r))["ligne"] if autres else None

    def modifier(self, r, op):
        self._verifier_ligne(r)
        self._ecrire(r, op)

    def supprimer(self, r):
        self._verifier_ligne(r)
        r0, r1 = self.bornes
        if r1 == r0 + 1:  # un tableau Excel garde au moins une ligne
            for n in ("Date", "Compte", "Libellé", "Catégorie", "Rentrée (€)", "Dépense (€)", "Remarque", "À exclure ?"):
                self.ws.cell(r, self.col[n]).value = None
            if not self.prevu_calcule():
                self.ws.cell(r, self.col[self.col_prevu]).value = None
            return
        self.ws.delete_rows(r)
        self._redimensionner(r1 - 1)

    def _verifier_ligne(self, r):
        r0, r1 = self.bornes
        if not r0 < r <= r1:
            raise ErreurClasseur("Cette opération n'existe plus : recharge la page.")

    def _redimensionner(self, derniere):
        debut = self.table.ref.split(":")[0]
        fin_col = re.sub(r"\d+", "", self.table.ref.split(":")[1])
        self.table.ref = f"{debut}:{fin_col}{derniere}"
        if self.table.autoFilter is not None:
            self.table.autoFilter.ref = self.table.ref

    def _validations(self):
        """openpyxl perd la liste des catégories en enregistrant : on remet toutes les listes."""
        r0, r1 = self.bornes
        L = openpyxl.utils.get_column_letter
        plage = lambda nom: f"{L(self.col[nom])}{r0 + 1}:{L(self.col[nom])}{r1}"  # noqa: E731
        self.ws.data_validations.dataValidation = []
        an = self.annee()
        dv = [
            DataValidation(type="date", operator="between", formula1=str((date(an, 1, 1) - date(1899, 12, 30)).days),
                           formula2=str((date(an, 12, 31) - date(1899, 12, 30)).days), allow_blank=True,
                           error=f"Mets une date de {an} (jj/mm/aaaa).", showErrorMessage=True, sqref=plage("Date")),
            DataValidation(type="list", formula1='"' + ",".join(COMPTES) + '"', allow_blank=True, sqref=plage("Compte")),
            DataValidation(type="list", formula1="'Par catégorie'!$A$2:$A$21", allow_blank=True, sqref=plage("Catégorie")),
            DataValidation(type="list", formula1='"Oui,Non"', allow_blank=True, sqref=plage("À exclure ?")),
        ]
        if not self.prevu_calcule():
            dv.append(DataValidation(type="list", formula1='"Oui,Non,Probable"', allow_blank=True, sqref=plage(self.col_prevu)))
        for d in dv:
            self.ws.add_data_validation(d)

    def enregistrer(self, dossier_sauvegardes, garder=20):
        """Sauvegarde l'ancienne version, puis remplace le fichier d'un coup (jamais à moitié écrit)."""
        self._validations()
        self.wb.calculation.fullCalcOnLoad = True  # Excel recalcule tout à l'ouverture
        dossier = Path(dossier_sauvegardes)
        dossier.mkdir(parents=True, exist_ok=True)
        horo = datetime.now().strftime("%Y-%m-%d_%H-%M-%S-%f")
        shutil.copy2(self.chemin, dossier / f"{self.chemin.stem} {horo}.xlsx")
        for vieux in sorted(dossier.glob(f"{self.chemin.stem} *.xlsx"))[:-garder]:
            vieux.unlink()
        fd, tmp = tempfile.mkstemp(suffix=".xlsx", dir=self.chemin.parent)
        os.close(fd)
        try:
            self.wb.save(tmp)
            os.replace(tmp, self.chemin)
        except PermissionError as e:
            raise ErreurClasseur("Le fichier est ouvert dans Excel : ferme-le, puis réessaie.") from e
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)


def lire_virement(form, annee):
    """Vérifie le formulaire de virement entre mes comptes, ou lève ErreurClasseur."""
    try:
        d = date.fromisoformat(form.get("date", ""))
    except ValueError:
        raise ErreurClasseur("La date n'est pas valide.")
    if d.year != annee:
        raise ErreurClasseur(f"La date doit être en {annee}, comme le fichier.")
    try:
        montant = round(float((form.get("montant") or "").replace(",", ".").replace(" ", "").replace("€", "")), 2)
    except ValueError:
        raise ErreurClasseur("Le montant n'est pas un nombre.")
    if not 0 < montant < 1_000_000:
        raise ErreurClasseur("Le montant doit être positif.")
    de, vers = form.get("de"), form.get("vers")
    if de not in COMPTES or vers not in COMPTES:
        raise ErreurClasseur("Choisis les deux comptes dans la liste.")
    if de == vers:
        raise ErreurClasseur("Les deux comptes doivent être différents.")
    return {"date": d, "montant": montant, "de": de, "vers": vers, "remarque": (form.get("remarque") or "").strip()[:200]}


def lire_operation(form, annee, prevu_manuel):
    """Vérifie le formulaire et renvoie une opération propre, ou lève ErreurClasseur."""
    try:
        d = date.fromisoformat(form.get("date", ""))
    except ValueError:
        raise ErreurClasseur("La date n'est pas valide.")
    if d.year != annee:
        raise ErreurClasseur(f"La date doit être en {annee}, comme le fichier.")
    libelle = (form.get("libelle") or "").strip()
    if not libelle or len(libelle) > 120:
        raise ErreurClasseur("Le libellé est obligatoire (120 caractères au plus).")
    m = (form.get("montant") or "").replace(",", ".").replace(" ", "").replace("€", "")
    try:
        montant = round(float(m), 2)
    except ValueError:
        raise ErreurClasseur("Le montant n'est pas un nombre.")
    if not 0 < montant < 1_000_000:
        raise ErreurClasseur("Le montant doit être positif.")
    compte = form.get("compte")
    if compte not in COMPTES:
        raise ErreurClasseur("Choisis un compte dans la liste.")
    op = {"date": d, "compte": compte, "libelle": libelle, "categorie": (form.get("categorie") or "").strip(),
          "montant": montant if form.get("sens") == "rentree" else -montant,
          "remarque": (form.get("remarque") or "").strip()[:200], "maman": form.get("maman") == "on"}
    if prevu_manuel:
        op["prevu_saisi"] = form.get("prevu") if form.get("prevu") in ("Oui", "Non", "Probable") else "Non"
    return op
