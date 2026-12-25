from src.customer.suggestions import suggest

BASE = dict(monthly_income=50000, credit_amount=200000, monthly_payment=10000,
            age=22, marital_status="single", active_loans=3,
            installments_12m=12, late_installments_12m=2)
CHANGEABLE = {"credit_amount", "monthly_payment", "active_loans", "late_installments_12m"}


def test_approved_application_gets_no_suggestion():
    assert suggest(BASE, lambda a: ("APPROVE", 0.02)) == []


def test_smallest_change_that_improves_the_result_is_suggested():
    def score(a):
        return ("REVIEW", 0.2) if a["credit_amount"] > 160000 else ("APPROVE", 0.05)

    assert suggest(BASE, score) == [{
        "kind": "credit", "changes": {"credit_amount": 160000},
        "decision": "APPROVE", "risk_score": 0.05, "improves": True}]


def test_change_without_effect_is_not_suggested():
    assert suggest(BASE, lambda a: ("REJECT", 0.6)) == []


def test_only_changeable_fields_are_tried():
    tried = set()

    def score(a):
        tried.update(k for k in a if a[k] != BASE[k])
        return "REJECT", 0.6

    suggest(BASE, score)
    assert tried == CHANGEABLE


def test_payment_never_exceeds_credit():
    def score(a):
        assert a["monthly_payment"] <= a["credit_amount"]
        return "REJECT", 0.6

    suggest({**BASE, "monthly_payment": 200000}, score)


def test_payment_is_lowered_to_the_income_limit_when_half_is_not_enough():
    def score(a):
        return ("REJECT", 0.1) if a["monthly_payment"] > 25000 else ("APPROVE", 0.05)

    found = suggest({**BASE, "monthly_payment": 80000}, score)
    assert {"monthly_payment": 25000} in [s["changes"] for s in found]
