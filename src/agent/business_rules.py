from dataclasses import dataclass
from typing import Callable, Dict

from src.config.limits import MAX_PAYMENT_SHARE, MIN_MONTHLY_INCOME_TL


@dataclass
class RuleResult:
    name: str
    score: float
    triggered: bool
    message: str


@dataclass(frozen=True)
class Rule:
    name: str
    points: int
    message: str
    applies: Callable[[Dict], bool]
    rejects: bool = False  # Tek başına olumsuz sonuç verir


def _late_ratio(r):
    paid = r["installments_12m"]
    return r["late_installments_12m"] / paid if paid else 0


# Tetiklenen her kural risk ekler (100 puan = 1,0)
RULES = [
    Rule("Low Income", 20, "Net monthly income is below the policy limit.",
         lambda r: r["monthly_income"] < MIN_MONTHLY_INCOME_TL),
    Rule("High Credit Exposure", 25, "The loan amount is more than twice the yearly income.",
         lambda r: r["credit_amount"] / (r["monthly_income"] * 12) > 2),
    Rule("High Payment Burden", 15, "The installment is above 30% of monthly income.",
         lambda r: r["monthly_payment"] / r["monthly_income"] > 0.30),
    Rule("Payment Over Limit", 0, "The installment is above half of monthly income.",
         lambda r: r["monthly_payment"] / r["monthly_income"] > MAX_PAYMENT_SHARE,
         rejects=True),
    Rule("Insufficient Employment", 20, "Less than one year in the current job.",
         lambda r: r["employment_status"] in ("employed", "civil_servant")
         and r["employment_years"] < 1),
    Rule("No Employment", 20, "Not currently working.",
         lambda r: r["employment_status"] == "not_working"),
    Rule("Young Applicant", 10, "Financial history may be short because of age.",
         lambda r: r["age"] < 25),
    Rule("Late Payment History", 25, "More than 40% of installments in the last 12 months were late.",
         lambda r: _late_ratio(r) > 0.40),
    Rule("Multiple Active Credits", 15, "Five or more open loans.",
         lambda r: r["active_loans"] >= 5),
    Rule("Large Household", 5, "A large household may increase monthly expenses.",
         lambda r: r["household_size"] >= 6),
]


class BusinessRuleEngine:
    """Başvuruyu kurallara göre değerlendirir."""

    def evaluate(self, request: Dict) -> Dict:

        triggered = [rule for rule in RULES if rule.applies(request)]
        rules = [
            RuleResult(rule.name, rule.points, True, rule.message)
            for rule in triggered
        ]
        total_score = sum(rule.score for rule in rules)

        return {
            "risk_score": min(total_score / 100, 1.0),
            "total_points": total_score,
            "rejects": any(rule.rejects for rule in triggered),
            "rules": rules
        }
