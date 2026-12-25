import pytest

from src.decision.engine import DecisionEngine


@pytest.fixture
def engine():
    
    return DecisionEngine.__new__(DecisionEngine)


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0.00, "APPROVE"),
        (0.0999, "APPROVE"),
        (0.10, "REVIEW"),
        (0.2499, "REVIEW"),
        (0.25, "REJECT"),
        (0.80, "REJECT"),
    ],
)
def test_decision_matrix(engine, score, expected):
    assert engine._decision_matrix(score) == expected


@pytest.mark.parametrize(
    ("score", "expected"),
    [
        (0.00, "LOW"),
        (0.0999, "LOW"),
        (0.10, "MEDIUM"),
        (0.2499, "MEDIUM"),
        (0.25, "HIGH"),
        (0.80, "HIGH"),
    ],
)
def test_risk_level(engine, score, expected):
    assert engine._risk_level(score) == expected


def test_confidence_is_within_expected_bounds(engine):
    confidence = engine._compute_confidence(
        model_score=0.20,
        business_score=0.30,
        policy_score=0.25,
        final_score=0.25,
    )

    assert 0.30 <= confidence <= 0.99
