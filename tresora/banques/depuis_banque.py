from datetime import date

from tresora import banques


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
    ref = t.get("entry_reference") or banques._cle(d, montant, libelle)
    o = banques._candidat(banques._cle("attente" if attente else "banque", uid, ref), date.fromisoformat(d[:10]), libelle, montant, compte, "banque")
    return o | {"attente": True} if attente else o
