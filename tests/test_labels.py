import importlib.util
from pathlib import Path

from src.decision.business_rules import RULES
from src.decision.policy_engine import PolicyEngine
from src.customer.features import FEATURES

# "streamlit" klasörü kütüphaneyle aynı adı taşıdığı için dosya yoluyla yüklenir
_path = Path(__file__).parents[1] / "streamlit/ui/labels.py"
_spec = importlib.util.spec_from_file_location("ui_labels", _path)
labels = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(labels)


def test_every_rule_policy_and_feature_has_a_label():
    application = dict(monthly_income=50000, credit_amount=1, household_size=1,
                       employment_status="retired", owns_home=True)
    sources = ["income", "employment", "credit", "family", "collateral"]
    matches = PolicyEngine().evaluate(
        application, [{"source": f"policy_{s}"} for s in sources])["matches"]

    assert {rule.name for rule in RULES} <= set(labels.RULE_LABELS)
    assert len(matches) == 5
    assert {m["policy"] for m in matches} <= set(labels.PASSED_POLICY_LABELS)
    assert set(FEATURES) <= set(labels.FEATURE_LABELS)


def test_number_formats():
    assert labels.money(1234567) == "1,234,567 TL"
    assert labels.percent(0.1079) == "10.8%"
