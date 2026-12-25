"""
Sonucu neyin iyileştireceğini bulur.

Her öneri, başvuru değiştirilip baştan değerlendirilerek hesaplanır. Yalnızca
kişinin değiştirebileceği bilgiler denenir; yaş, medeni durum gibi bilgiler değil.
"""

from typing import Callable

from src.config.limits import MAX_PAYMENT_SHARE
from src.customer.term import term

ORDER = {"APPROVE": 0, "REVIEW": 1, "REJECT": 2}

# Sonucu değiştirmese de gösterilecek en küçük risk düşüşü
MIN_DROP = 0.01

# Tutar ve taksit en fazla yarıya, taksit gerekirse gelir sınırına indirilir
SHARES = [share / 100 for share in range(95, 45, -5)]


def _round_down(amount: float) -> int:
    step = 1000 if amount >= 10000 else 100 if amount >= 1000 else 1
    return max(1, int(amount // step * step))


def _options(a: dict) -> dict[str, list[dict]]:
    """Öneri türü -> denenecek değişiklikler, en küçükten en büyüğe."""

    def reduced(*fields):
        return [{f: _round_down(a[f] * share) for f in fields} for share in SHARES]

    payments = reduced("monthly_payment")
    limit = _round_down(a["monthly_income"] * MAX_PAYMENT_SHARE)
    if limit < payments[-1]["monthly_payment"]:
        payments.append({"monthly_payment": limit})

    options = {
        "credit": reduced("credit_amount"),
        "payment": payments,
        "both": reduced("credit_amount", "monthly_payment"),
        "loans": [{"active_loans": n} for n in range(a["active_loans"] - 1, -1, -1)],
    }
    if a["late_installments_12m"]:
        options["late"] = [{"late_installments_12m": 0}]
    return options


def suggest(application: dict, score: Callable[[dict], tuple[str, float]]) -> list[dict]:
    """
    score(başvuru) -> (karar, risk).

    Her tür için sonucu iyileştiren en küçük değişikliği döndürür. Sonuç hiç
    değişmiyorsa riski en çok düşüren değişikliği verir.
    """
    status, risk = score(application)
    if status == "APPROVE":
        return []

    found = []
    for kind, options in _options(application).items():

        tried = []
        for changes in options:
            changed = {**application, **changes}
            if changed["monthly_payment"] > changed["credit_amount"]:
                continue
            # Tutarı veya taksiti değiştiren öneri yasal vadeyi aşmamalı
            if kind in ("credit", "payment", "both") and term(
                    changed["credit_amount"], changed["monthly_payment"])["over_limit"]:
                continue
            new_status, new_risk = score(changed)
            tried.append({"kind": kind, "changes": changes,
                          "decision": new_status, "risk_score": new_risk})
            if ORDER[new_status] < ORDER[status]:
                break
        if not tried:
            continue

        best = tried[-1]
        if best["decision"] == status:
            lowest = min(t["risk_score"] for t in tried)
            if risk - lowest < MIN_DROP:
                continue
            # Aynı düşüşü sağlayan en küçük değişiklik
            best = next(t for t in tried if t["risk_score"] <= lowest + 1e-9)

        found.append({**best, "improves": best["decision"] != status})

    # İkisini birden düşürmek, tek başına yeten bir değişiklikten iyi değilse gereksiz
    single = [s for s in found if s["kind"] in ("credit", "payment")]
    found = [
        s for s in found if s["kind"] != "both" or not any(
            ORDER[o["decision"]] <= ORDER[s["decision"]]
            and (o["improves"] or o["risk_score"] <= s["risk_score"] + MIN_DROP)
            for o in single)
    ]
    return sorted(found, key=lambda s: (ORDER[s["decision"]], s["risk_score"]))
