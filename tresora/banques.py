"""Comptes bancaires : synchro Enable Banking et import de relevés CSV ou OFX, transformés en opérations à valider.

Seule partie de Trésora qui va sur internet, et seulement quand l'utilisateur clique (lier, synchroniser).
L'état (identifiant d'application, comptes reliés, opérations à valider) reste dans un dossier local non versionné.
"""
import csv
import hashlib
import io
import json
import os
import re
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

API = "https://api.enablebanking.com"
ACCES_MAX = timedelta(days=180)  # durée d'accès demandée, réduite si la banque en permet moins


class ErreurBanque(Exception):
    """Message lisible à afficher tel quel à l'utilisateur."""


class PeriodeRefusee(ErreurBanque):
    """La banque refuse de remonter aussi loin dans le passé."""


# ---------- état local ----------
def charger(dossier):
    f = Path(dossier) / "etat.json"
    try:
        etat = json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        etat = {}
    for k, v in (("app_id", ""), ("liste", {}), ("en_attente", {}), ("comptes", {}), ("a_valider", []), ("vus", []), ("attente_debit", []), ("attente_validee", [])):
        etat.setdefault(k, v)
    return etat


def enregistrer(dossier, etat):
    dossier = Path(dossier)
    dossier.mkdir(exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=dossier, suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(etat, f, ensure_ascii=False, indent=1)
    os.replace(tmp, dossier / "etat.json")  # jamais d'état à moitié écrit


def cle_enregistree(dossier):
    return (Path(dossier) / "cle.pem").is_file()


def _charger_cle(pem, mot_de_passe):
    try:
        return serialization.load_pem_private_key(pem, password=mot_de_passe.encode() or None)
    except (ValueError, TypeError):
        return None


def chiffrer_cle(contenu, mot_de_passe):
    """Vérifie une clé privée RSA envoyée et la renvoie chiffrée par le mot de passe (PEM)."""
    if len(mot_de_passe) < 8:
        raise ErreurBanque("Choisis un mot de passe d'au moins 8 caractères pour protéger la clé.")
    if b"PRIVATE KEY-----" not in contenu[:200]:
        raise ErreurBanque("Ce fichier n'est pas une clé privée (il doit commencer par -----BEGIN … PRIVATE KEY-----).")
    cle = _charger_cle(contenu, "") or _charger_cle(contenu, mot_de_passe)  # en clair, ou déjà chiffrée avec ce mot de passe
    if not isinstance(cle, rsa.RSAPrivateKey):
        raise ErreurBanque("Cette clé privée est illisible : RSA attendue, en clair ou chiffrée avec ce mot de passe.")
    return cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                             serialization.BestAvailableEncryption(mot_de_passe.encode()))


def ouvrir_cle(dossier, mot_de_passe):
    """Déchiffre la clé du disque ; le résultat ne vit qu'en mémoire."""
    f = Path(dossier) / "cle.pem"
    cle = _charger_cle(f.read_bytes(), mot_de_passe) if f.is_file() and mot_de_passe else None
    if cle is None:
        raise ErreurBanque("Mot de passe de la clé incorrect.")
    return cle.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()).decode()


# ---------- API Enable Banking ----------
def jeton(app_id, cle):
    maintenant = int(time.time())
    return jwt.encode({"iss": "enablebanking.com", "aud": "api.enablebanking.com", "iat": maintenant, "exp": maintenant + 3600},
                      cle, algorithm="RS256", headers={"kid": app_id})


def appel(methode, chemin, app_id, cle, corps=None, params=None):
    if not app_id or not cle:
        raise ErreurBanque("Renseigne l'identifiant de l'application et déverrouille la clé privée avec son mot de passe.")
    url = API + chemin + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, method=methode, data=json.dumps(corps).encode() if corps is not None else None,
                                 headers={"Authorization": f"Bearer {jeton(app_id, cle)}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            detail = json.loads(e.read())
        except ValueError:
            detail = {}
        code = str(detail.get("error") or detail.get("code") or "")
        if e.code == 401 or code == "EXPIRED_SESSION":
            raise ErreurBanque("L'accès à la banque a expiré ou a été refusé : relie la banque à nouveau.")
        if e.code == 403 and "not active" in str(detail.get("message", "")).lower():
            raise ErreurBanque("L'application Enable Banking n'est pas encore active : sur enablebanking.com, clique sur "
                               "« Activate by linking accounts » et relie tes comptes, puis réessaie.")
        if code == "WRONG_TRANSACTIONS_PERIOD":
            raise PeriodeRefusee("La banque refuse de remonter aussi loin dans le passé.")
        if e.code == 429 or code == "ASPSP_RATE_LIMIT_EXCEEDED":
            raise ErreurBanque("La banque limite le nombre de synchros par jour : réessaie dans quelques heures.")
        raise ErreurBanque(f"Enable Banking a refusé la demande ({e.code}) : {detail.get('message') or code or 'sans détail'}.")
    except (urllib.error.URLError, TimeoutError):
        raise ErreurBanque("Impossible de joindre Enable Banking : vérifie la connexion internet.")


def liste_banques(app_id, cle, pays="FR"):
    """{nom: durée d'accès max en secondes} des banques du pays qui donnent accès aux comptes."""
    rep = appel("GET", "/aspsps", app_id, cle, params={"country": pays, "service": "AIS", "psu_type": "personal"})
    return {a["name"]: int(a.get("maximum_consent_validity") or ACCES_MAX.total_seconds()) for a in rep.get("aspsps", [])}


def demarrer(app_id, cle, banque, pays, etat_aleatoire, retour, duree_max):
    jusqua = datetime.now(timezone.utc) + min(ACCES_MAX, timedelta(seconds=duree_max)) - timedelta(minutes=5)
    rep = appel("POST", "/auth", app_id, cle, corps={
        "access": {"valid_until": jusqua.isoformat()}, "aspsp": {"name": banque, "country": pays},
        "state": etat_aleatoire, "redirect_url": retour, "psu_type": "personal", "language": "fr"})
    if not rep.get("url"):
        raise ErreurBanque("Enable Banking n'a pas renvoyé de page de connexion.")
    return rep["url"]


def ouvrir_session(app_id, cle, code):
    rep = appel("POST", "/sessions", app_id, cle, corps={"code": code})
    comptes = {}
    for a in rep.get("accounts", []):
        iban = (a.get("account_id") or {}).get("iban") or ""
        comptes[a["uid"]] = {"nom": a.get("name") or a.get("product") or "Compte", "fin": iban[-4:],
                             "banque": (rep.get("aspsp") or {}).get("name", ""), "jusqua": (rep.get("access") or {}).get("valid_until", ""),
                             "plan": "", "solde": None, "depuis": ""}
    return comptes


def transactions(app_id, cle, uid, depuis):
    out, suite = [], None
    for _ in range(50):  # garde-fou : 50 pages au plus
        params = {"date_from": depuis.isoformat()}
        if suite:
            params["continuation_key"] = suite
        rep = appel("GET", f"/accounts/{uid}/transactions", app_id, cle, params=params)
        out += rep.get("transactions", [])
        suite = rep.get("continuation_key")
        if not suite:
            break
    return out


def solde(app_id, cle, uid):
    soldes = appel("GET", f"/accounts/{uid}/balances", app_id, cle).get("balances", [])
    prefere = ("CLAV", "ITAV", "CLBD", "XPCD")
    soldes.sort(key=lambda b: prefere.index(b.get("balance_type")) if b.get("balance_type") in prefere else len(prefere))
    return round(float(soldes[0]["balance_amount"]["amount"]), 2) if soldes else None


# ---------- vers des opérations candidates ----------
def _cle(*morceaux):
    return hashlib.sha256("|".join(map(str, morceaux)).encode()).hexdigest()[:20]  # reconnaît une opération déjà vue


def _candidat(cle, d, libelle, montant, compte, source):
    return {"cle": cle, "date": d.isoformat(), "libelle": " ".join(libelle.split())[:120] or "Sans libellé",
            "montant": round(montant, 2), "compte": compte, "source": source}


def depuis_banque(t, uid, compte):
    """Une transaction Enable Banking devient une opération candidate ; « attente » si la banque ne l'a pas encore débitée."""
    statut = t.get("status", "BOOK")
    if statut not in ("BOOK", "PDNG", "HOLD"):
        return None  # annulée, rejetée…
    attente = statut != "BOOK"
    d = (t.get("transaction_date") or t.get("value_date") or t.get("booking_date")) if attente else \
        (t.get("booking_date") or t.get("value_date") or t.get("transaction_date"))
    if not d:
        return None
    montant = abs(float(t["transaction_amount"]["amount"]))
    if t.get("credit_debit_indicator") == "DBIT" or str(t["transaction_amount"]["amount"]).startswith("-"):
        montant = -montant
    tiers = (t.get("creditor") if montant < 0 else t.get("debtor")) or {}
    libelle = " ".join(t.get("remittance_information") or []) or tiers.get("name") or ""
    ref = t.get("entry_reference") or _cle(d, montant, libelle)
    o = _candidat(_cle("attente" if attente else "banque", uid, ref), date.fromisoformat(d[:10]), libelle, montant, compte, "banque")
    return o | {"attente": True} if attente else o


def _debite(p, b):
    """La version débitée b correspond à l'opération en attente p : même compte, même montant, 0 à 10 jours plus tard."""
    return b["compte"] == p["compte"] and b["montant"] == p["montant"] and 0 <= (date.fromisoformat(b["date"]) - date.fromisoformat(p["date"])).days <= 10


def suivre_attente(etat, candidats, comptes):
    """Range les opérations en attente à part, hors Excel, et fait le tri à chaque synchro des comptes du plan « comptes ».

    Renvoie (candidats débités à trier, nouvelles en attente, débitées depuis, disparues)."""
    vues_en_attente = {c["cle"] for c in candidats if c.get("attente")}
    passees = [c for c in candidats if not c.get("attente")]
    utilisees, deja_valide, debitees, disparues = set(), set(), 0, 0
    garder = []
    for p in etat["attente_debit"]:
        if p["compte"] not in comptes:
            garder.append(p)
            continue
        b = next((b for b in passees if b["cle"] not in utilisees and _debite(p, b)), None)
        if b:  # la banque l'a débitée : la version débitée suit le circuit normal (« à valider »)
            utilisees.add(b["cle"])
            debitees += 1
            continue
        if p["cle"] not in vues_en_attente and not p.get("disparue"):
            p["disparue"] = True  # paiement temporaire levé (caution, pré-autorisation) : proposé à la suppression
            disparues += 1
        garder.append(p)
    # passée en « débitée » à la main (encore à valider, ou déjà dans le plan) : quand la banque la débite vraiment,
    # on ne la propose pas une 2e fois ; oubliée au bout de 15 jours sans débit
    limite = (date.today() - timedelta(days=15)).isoformat()
    etat["attente_validee"] = [a for a in etat["attente_validee"] if a["date"] >= limite]
    for a in etat["a_valider"] + etat["attente_validee"]:
        if a.get("venait_attente"):
            b = next((b for b in passees if b["cle"] not in utilisees and _debite(a, b)), None)
            if b:
                utilisees.add(b["cle"])
                deja_valide.add(b["cle"])
                etat["vus"].append(b["cle"])
                a.pop("venait_attente")
    connues = {p["cle"] for p in garder} | set(etat["vus"])
    nouvelles = [c for c in candidats if c.get("attente") and c["cle"] not in connues]
    etat["attente_debit"] = garder + nouvelles
    return [b for b in passees if b["cle"] not in deja_valide], len(nouvelles), debitees, disparues


def _normal(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


def _date(s):
    s = s.strip()
    for f in ("%d/%m/%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%m-%Y", "%d.%m.%Y", "%Y%m%d"):
        try:
            return datetime.strptime(s[:10] if f == "%Y-%m-%d" else s, f).date()
        except ValueError:
            pass
    return None


def _montant(s):
    s = re.sub(r"[\s\u00a0\u202f€]|EUR", "", s or "")
    if "," in s and "." in s:
        s = s.replace(".", "") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    s = s.replace(",", ".")
    if s.startswith("+"):
        s = s[1:]
    return float(s) if re.fullmatch(r"-?\d+(\.\d+)?", s) else None


def _texte(contenu):
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return contenu.decode(enc)
        except UnicodeDecodeError:
            pass
    raise ErreurBanque("Le relevé n'est pas un fichier texte lisible.")


def lire_csv(contenu, compte):
    """Relevé CSV de banque : colonnes date, libellé et montant (ou débit et crédit) trouvées par leur titre."""
    texte = _texte(contenu)
    sep = max(";,\t", key=lambda c: texte[:4000].count(c))
    lignes = list(csv.reader(io.StringIO(texte), delimiter=sep))
    for i, entete in enumerate(lignes[:30]):  # certaines banques mettent quelques lignes avant les titres
        noms = [_normal(c) for c in entete]
        col = lambda *mots: next((j for j, n in enumerate(noms) for m in mots if n.startswith(m)), None)  # noqa: E731
        c_date = col("dateoperation", "datedoperation", "date", "dateop")
        c_lib = col("libelle", "label", "description", "intitule", "detail", "nature", "operation")
        c_mt, c_deb, c_cre = col("montant", "amount", "valeur"), col("debit"), col("credit")
        if c_date is not None and c_lib is not None and (c_mt is not None or c_deb is not None or c_cre is not None):
            break
    else:
        raise ErreurBanque("Je ne trouve pas les colonnes date, libellé et montant dans ce relevé.")
    out, deja = [], {}
    for ligne in lignes[i + 1:]:
        if len(ligne) <= max(x for x in (c_date, c_lib, c_mt, c_deb, c_cre) if x is not None):
            continue
        d = _date(ligne[c_date])
        if c_mt is not None:
            m = _montant(ligne[c_mt])
        else:
            deb = _montant(ligne[c_deb]) if c_deb is not None else None
            cre = _montant(ligne[c_cre]) if c_cre is not None else None
            m = (cre or 0) - abs(deb or 0) if (deb is not None or cre is not None) else None
        if not d or m is None or m == 0:
            continue
        base = (compte, d, round(m, 2), ligne[c_lib].strip())
        deja[base] = deja.get(base, 0) + 1  # deux achats identiques le même jour restent deux opérations
        out.append(_candidat(_cle("csv", *base, deja[base]), d, ligne[c_lib], m, compte, "relevé"))
    return out


def lire_ofx(contenu, compte):
    texte = _texte(contenu)
    out = []
    for bloc in re.findall(r"<STMTTRN>(.*?)(?:</STMTTRN>|(?=<STMTTRN>)|</BANKTRANLIST>)", texte, re.S | re.I):
        champ = lambda nom: (re.search(rf"<{nom}>([^<\r\n]*)", bloc, re.I) or [None, ""])[1].strip()  # noqa: E731
        d, m = _date(champ("DTPOSTED")[:8]), _montant(champ("TRNAMT"))
        if not d or m is None:
            continue
        libelle = " ".join(x for x in (champ("NAME"), champ("MEMO")) if x)
        out.append(_candidat(_cle("ofx", compte, champ("FITID") or (d, m, libelle)), d, libelle, m, compte, "relevé"))
    if not out:
        raise ErreurBanque("Aucune opération trouvée dans ce fichier OFX.")
    return out


def lire_releve(nom, contenu, compte):
    if len(contenu) > 5 * 1024 * 1024:
        raise ErreurBanque("Ce relevé est trop gros (5 Mo au plus).")
    return lire_ofx(contenu, compte) if nom.lower().endswith((".ofx", ".qfx")) or b"<OFX>" in contenu[:2000].upper() \
        else lire_csv(contenu, compte)


# ---------- tri : déjà dans le plan, catégorie devinée ----------
_BRUIT = {"carte", "cb", "prlv", "prelevement", "vir", "virement", "sepa", "paiement", "achat", "retrait", "dab", "inst",
          "recu", "emis", "de", "du", "le", "la", "les", "par", "pour", "x", "fac", "facture", "europe", "france", "sas", "sa"}


def _mot_cle(libelle):
    for mot in re.split(r"[^\w]+", unicodedata.normalize("NFKD", libelle).encode("ascii", "ignore").decode().lower()):
        if len(mot) >= 3 and not mot.isdigit() and mot not in _BRUIT and not re.search(r"\d{2}", mot):
            return mot
    return ""


def deviner_categorie(libelle, ops_plan):
    """Catégorie de la dernière opération du plan qui partage le mot principal du libellé."""
    mot = _mot_cle(libelle)
    if not mot:
        return ""
    for o in sorted(ops_plan, key=lambda o: (o["date"] or date.min, o["ligne"]), reverse=True):
        if mot in _normal(o["libelle"]) and o["categorie"] != "Sans catégorie":
            return o["categorie"]
    return ""


def deviner_livret(libelle, compte):
    """« VIR LIVRET JEUNE … » sur le compte courant : virement avec ce livret (son solde suit sans être relié)."""
    texte = " ".join(re.split(r"[^\w]+", _normal_espaces(libelle)))
    for nom, motif in (("Livret jeune", r"\blivret jeune\b|\bliv jeune\b"), ("Livret A", r"\blivret a\b|\bliv a\b")):
        if nom != compte and re.search(motif, texte):
            return "virement:" + nom
    return ""


def _normal_espaces(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


def trier(candidats, etat, ops_plan, annee):
    """Ajoute à « à valider » ce qui est nouveau ; renvoie (ajoutés, déjà dans le plan, hors de l'année)."""
    vus = set(etat["vus"]) | {a["cle"] for a in etat["a_valider"]}
    # chaque opération du plan ne peut couvrir qu'un seul candidat ; ±3 jours car la banque passe souvent l'opération plus tard
    libres = [o for o in ops_plan if o["date"]]
    ajoutes = deja = hors = 0
    for c in sorted(candidats, key=lambda c: c["date"]):
        if c["cle"] in vus:
            continue
        d = date.fromisoformat(c["date"])
        if d.year != annee:
            hors += 1
            continue
        pareil = [o for o in libres if o["compte"] == c["compte"] and round(o["montant"], 2) == c["montant"]
                  and abs((o["date"] - d).days) <= 3]
        if pareil:
            libres.remove(min(pareil, key=lambda o: abs((o["date"] - d).days)))
            deja += 1
            etat["vus"].append(c["cle"])
            continue
        etat["a_valider"].append({**c, "categorie": deviner_livret(c["libelle"], c["compte"]) or deviner_categorie(c["libelle"], ops_plan)})
        vus.add(c["cle"])
        ajoutes += 1
    del etat["vus"][:-5000]  # la mémoire des opérations déjà vues ne grossit pas sans fin
    return ajoutes, deja, hors
