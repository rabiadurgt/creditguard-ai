"""
Kredi simülatörünün verisi.

Tutar değişirken taksit aynı oranda değişir, yani geri ödeme süresi sabit kalır.
Her nokta, başvuru o değerlerle baştan değerlendirilerek hesaplanır.
"""

from typing import Callable

from src.config.limits import MAX_PAYMENT_SHARE
from src.customer.term import highest_amount, term

STEP_TL = 1000
CURVE_POINTS = 80


def simulate(application: dict, score: Callable[[dict], tuple[str, float]]) -> dict:
    """score(başvuru) -> (karar, risk puanı)."""
    credit = application["credit_amount"]
    payment_per_tl = application["monthly_payment"] / credit
    limit = MAX_PAYMENT_SHARE * application["monthly_income"] / payment_per_tl

    def point(amount: float) -> dict:
        payment = amount * payment_per_tl
        decision, risk = score(
            {**application, "credit_amount": amount, "monthly_payment": payment})
        return {"credit_amount": amount, "monthly_payment": payment,
                "decision": decision, "score": risk}

    current_term = term(credit, application["monthly_payment"])
    legal = highest_amount(current_term["months"])

    # Tutar arttıkça risk düşmediği için ikiye bölerek aramak yeterli
    low, high = 0, int(min(limit, legal) // STEP_TL)
    while low < high:
        middle = (low + high + 1) // 2
        if point(middle * STEP_TL)["decision"] == "APPROVE":
            low = middle
        else:
            high = middle - 1

    top = max(limit * 1.2, credit)  # Sınırın ötesi de görünsün
    amounts = {top * i / CURVE_POINTS for i in range(1, CURVE_POINTS + 1)} | {credit}

    return {
        "current": point(credit),
        "highest_approved": point(low * STEP_TL) if low else None,
        "term": current_term,
        # En yüksek tutarı risk değil, yasal vade belirliyor
        "limited_by_term": low * STEP_TL == legal,
        "curve": [point(amount) for amount in sorted(amounts)],
    }
