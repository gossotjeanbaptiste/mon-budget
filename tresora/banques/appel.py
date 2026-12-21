import json
import urllib.request

from tresora import banques


def appel(methode, chemin, app_id, cle, corps=None, params=None):
    if not app_id or not cle:
        raise banques.ErreurBanque("Renseigne l'identifiant de l'application et déverrouille la clé privée avec son mot de passe.")
    url = banques.API + chemin + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, method=methode, data=json.dumps(corps).encode() if corps is not None else None,
                                 headers={"Authorization": f"Bearer {banques.jeton(app_id, cle)}", "Content-Type": "application/json"})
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
            raise banques.ErreurBanque("L'accès à la banque a expiré ou a été refusé : relie la banque à nouveau.")
        if e.code == 403 and "not active" in str(detail.get("message", "")).lower():
            raise banques.ErreurBanque("L'application Enable Banking n'est pas encore active : sur enablebanking.com, clique sur "
                               "« Activate by linking accounts » et relie tes comptes, puis réessaie.")
        if code == "WRONG_TRANSACTIONS_PERIOD":
            raise banques.PeriodeRefusee("La banque refuse de remonter aussi loin dans le passé.")
        if e.code == 429 or code == "ASPSP_RATE_LIMIT_EXCEEDED":
            raise banques.ErreurBanque("La banque limite le nombre de synchros par jour : réessaie dans quelques heures.")
        raise banques.ErreurBanque(f"Enable Banking a refusé la demande ({e.code}) : {detail.get('message') or code or 'sans détail'}.")
    except (urllib.error.URLError, TimeoutError):
        raise banques.ErreurBanque("Impossible de joindre Enable Banking : vérifie la connexion internet.")
