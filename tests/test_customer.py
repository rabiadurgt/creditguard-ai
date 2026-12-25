import math

import pytest
from pydantic import ValidationError

from src.decision.business_rules import BusinessRuleEngine
from src.decision.engine import DecisionEngine
from src.customer.features import FEATURES, from_application
from src.customer.schema import CustomerApplication

GOOD = dict(
    monthly_income=60000, credit_amount=200000, monthly_payment=10000,
    age=40, education="higher", marital_status="married",
    household_size=3, children=1, employment_status="employed",
    employment_years=10, housing="own_or_family_house", owns_home=True,
    owns_car=True, active_loans=1, installments_12m=12, late_installments_12m=0,
)
POLICIES = [{"policy": f"policy_{p}"} for p in
            ("income", "credit", "employment", "family", "collateral")]


def app(**changes):
    return CustomerApplication(**{**GOOD, **changes}).model_dump()


def test_features_match_model_columns():
    X = from_application(app())
    assert list(X.columns) == list(FEATURES)
    assert X["payment_income_ratio"].iloc[0] == pytest.approx(1 / 6)
    assert X["late_ratio_12m"].iloc[0] == 0


def test_no_installments_means_unknown_late_ratio():
    X = from_application(app(installments_12m=0))
    assert math.isnan(X["late_ratio_12m"].iloc[0])


@pytest.mark.parametrize("changes", [
    {"monthly_income": 0},
    {"children": 3},
    {"late_installments_12m": 13},
    {"employment_years": 30},
    {"monthly_payment": 300000},
])
def test_inconsistent_answers_are_rejected(changes):
    with pytest.raises(ValidationError):
        app(**changes)


def test_active_loans_rule_triggers():
    names = [r.name for r in BusinessRuleEngine().evaluate(app(active_loans=6))["rules"]]
    assert names == ["Multiple Active Credits"]


def test_rules_can_tighten_the_decision():
    bad = app(monthly_income=7000, credit_amount=250000, monthly_payment=9000,
              age=22, employment_years=0, household_size=7, active_loans=9,
              late_installments_12m=11)
    result = DecisionEngine().decide(bad, 0.05, [], POLICIES)
    assert result["decision"] == "REJECT"
    assert len(result["matched_policies"]) == 5


def test_rules_never_loosen_the_decision():
    result = DecisionEngine().decide(app(), 0.30, [], POLICIES)
    assert result["decision"] == "REJECT"


def test_clean_application_is_approved():
    result = DecisionEngine().decide(app(), 0.04, [], POLICIES)
    assert result["decision"] == "APPROVE"
    assert "Dikkat edilen" not in result["reason"]


def test_vector_search_skips_missing_results():
    from src.rag.vector_store import FAISSStore

    store = FAISSStore(2)
    store.add([[0, 1], [1, 0]], ["a", "b"])
    assert [r["text"] for r in store.search([0, 1], k=10)] == ["a", "b"]


def test_income_limit_matches_policy_text():
    from pathlib import Path

    from src.config.limits import MIN_MONTHLY_INCOME_TL

    text = Path("data/policies/policy_income.md").read_text(encoding="utf-8")
    assert f"{MIN_MONTHLY_INCOME_TL} TL" in text

    def low_income(income):
        rules = BusinessRuleEngine().evaluate(app(monthly_income=income))["rules"]
        return "Low Income" in [r.name for r in rules]

    assert low_income(MIN_MONTHLY_INCOME_TL - 1)
    assert not low_income(MIN_MONTHLY_INCOME_TL)


def test_model_inputs_do_not_depend_on_currency():
    scaled = app(monthly_income=600, credit_amount=2000, monthly_payment=100)
    assert from_application(scaled).equals(from_application(app()))


@pytest.mark.parametrize("field, values", [
    ("monthly_payment", range(5000, 30001, 1000)),
    ("credit_amount", range(50000, 1000001, 25000)),
])
def test_risk_never_drops_when_the_burden_grows(field, values):
    import lightgbm as lgb

    model = lgb.Booster(model_file="artifacts/models/customer_model.txt")
    for person in ({}, dict(monthly_income=45000, age=30, education="secondary",
                            employment_years=2, housing="rented", owns_home=False)):
        scores = [model.predict(from_application(app(**person, **{field: v})))[0]
                  for v in values]
        assert scores == sorted(scores)


@pytest.mark.parametrize("payment, expected", [(30000, "APPROVE"), (30001, "REJECT")])
def test_payment_over_half_of_income_is_always_rejected(payment, expected):
    result = DecisionEngine().decide(app(monthly_payment=payment), 0.01, [], POLICIES)
    assert result["decision"] == expected
    assert result["decision_score"] >= 0.25 or expected == "APPROVE"
