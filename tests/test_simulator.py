from src.customer.simulator import simulate

BASE = dict(monthly_income=50000, credit_amount=200000, monthly_payment=10000)


def test_highest_approved_amount_is_the_last_one_before_the_result_changes():
    def score(a):
        return ("APPROVE", 0.05) if a["credit_amount"] <= 312000 else ("REVIEW", 0.15)

    best = simulate(BASE, score)["highest_approved"]
    assert best["credit_amount"] == 312000
    assert best["monthly_payment"] == 15600


def test_payment_stays_within_half_of_the_income():
    best = simulate(BASE, lambda a: ("APPROVE", 0.01))["highest_approved"]
    assert best["monthly_payment"] == 25000


def test_no_amount_when_nothing_is_approved():
    assert simulate(BASE, lambda a: ("REJECT", 0.6))["highest_approved"] is None


def test_curve_contains_the_current_point():
    simulation = simulate({**BASE, "monthly_payment": 40000}, lambda a: ("REVIEW", 0.2))
    amounts = [p["credit_amount"] for p in simulation["curve"]]
    assert amounts == sorted(amounts)
    assert amounts[-1] == simulation["current"]["credit_amount"] == 200000
