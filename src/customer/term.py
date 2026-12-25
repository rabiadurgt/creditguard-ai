"""Geri ödeme süresinin yasal vade sınırına uygunluğu."""

from math import ceil

from src.config.limits import TERM_LIMITS


def term(credit_amount: float, monthly_payment: float) -> dict:
    """
    Tutar / taksit faizi içermez; gerçek süre daha uzundur. Bu yüzden yalnızca
    faizsiz bile sınırı aşan başvurular "over_limit" olur.
    """
    months = ceil(credit_amount / monthly_payment)
    max_months = next(limit for top, limit in TERM_LIMITS if credit_amount <= top)
    return {
        "months": months,
        "max_months": max_months,
        "over_limit": months > max_months,
        "min_payment": ceil(credit_amount / max_months),
    }


def highest_amount(months: int) -> float:
    """Bu sürede geri ödenmesine izin verilen en yüksek tutar."""
    return max((top for top, limit in TERM_LIMITS if months <= limit), default=0)
