import pytest

from src.customer.simulator import simulate
from src.customer.suggestions import suggest
from src.customer.term import term

BASE = dict(monthly_income=50000, credit_amount=400000, monthly_payment=20000,
            active_loans=0, late_installments_12m=0)


def approve(a):
    return "APPROVE", 0.01


@pytest.mark.parametrize("credit, payment, max_months, over", [
    (250000, 7000, 36, False),    # 36 ay
    (250000, 6900, 36, True),     # 37 ay
    (250001, 10000, 24, True),    # 26 ay, üst dilim
    (240000, 10000, 36, False),
    (480000, 20000, 24, False),   # tam 24 ay
    (400000, 2200, 24, True),
])
def test_legal_term(credit, payment, max_months, over):
    result = term(credit, payment)
    assert (result["max_months"], result["over_limit"]) == (max_months, over)
    assert not term(credit, result["min_payment"])["over_limit"]


def test_suggestions_stay_within_the_legal_term():
    # Taksit düştükçe risk azalıyor; sınırsız öneri 10.000 TL olurdu (40 ay)
    found = suggest(BASE, lambda a: ("REVIEW", a["monthly_payment"] / 100000))
    payments = [s["changes"]["monthly_payment"] for s in found if s["kind"] == "payment"]
    assert payments == [17000]


def test_no_amount_or_payment_suggestion_when_all_exceed_the_legal_term():
    application = {**BASE, "monthly_payment": 2200, "late_installments_12m": 1}
    found = suggest(application, lambda a: (
        "REVIEW", 0.1 + a["monthly_payment"] / 100000 + a["credit_amount"] / 1e7
        + a["late_installments_12m"] / 10))
    assert [s["kind"] for s in found] == ["late"]


@pytest.mark.parametrize("payment, highest, limited", [
    (20000, 500000, False),   # 20 ay: gelir sınırı belirler
    (13000, 250000, True),    # 31 ay: 250.000 TL'ye kadar serbest
    (2200, None, True),       # 182 ay: hiçbir tutarda olmaz
])
def test_simulator_respects_the_legal_term(payment, highest, limited):
    simulation = simulate({**BASE, "monthly_payment": payment}, approve)
    best = simulation["highest_approved"]
    assert (best and best["credit_amount"]) == highest
    assert simulation["limited_by_term"] is limited
