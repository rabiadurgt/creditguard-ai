from typing import Dict, List

from src.config.limits import MIN_MONTHLY_INCOME_TL


class PolicyEngine:
    """
    Başvuruyu getirilen politika belgelerine göre değerlendirir.
    Eşikler data/policies altındaki metinlerle aynıdır.
    """

    def evaluate(self, request: Dict, policies: List[dict]) -> Dict:

        annual_income = request["monthly_income"] * 12
        working = request["employment_status"] in ("employed", "civil_servant")

        # kaynak: (ad, uygun mu, risk puanı, uygunsa mesaj, değilse durum, mesaj)
        checks = {
            "policy_income": (
                "Income Policy",
                request["monthly_income"] >= MIN_MONTHLY_INCOME_TL, 0.20,
                "Income meets the policy limit.",
                "WARNING", "Income is below the policy limit."),
            "policy_employment": (
                "Employment Policy",
                request["employment_status"] == "retired"
                or (working and request["employment_years"] >= 1), 0.20,
                "Employment is sufficient.",
                "FAIL", "Less than one year in the job, or not working."),
            "policy_credit": (
                "Credit Policy",
                request["credit_amount"] / annual_income <= 2, 0.30,
                "The loan amount fits the income.",
                "FAIL", "The loan amount is more than twice the yearly income."),
            "policy_family": (
                "Family Policy", request["household_size"] <= 5, 0.10,
                "Household size is acceptable.",
                "WARNING", "A large household may increase monthly expenses."),
            "policy_collateral": (
                "Collateral Policy", request["owns_home"], 0.05,
                "Owning a home strengthens the application.",
                "INFO", "No home that could serve as collateral was reported."),
        }

        matches, score, seen = [], 0.0, set()

        for policy in policies:

            source = policy.get("source", policy.get("policy", ""))

            # Aynı belgenin birden fazla parçası gelirse bir kez say
            if source not in checks or source in seen:
                continue
            seen.add(source)

            name, passed, points, ok_message, bad_status, bad_message = checks[source]

            if not passed:
                score += points

            matches.append({
                "policy": name,
                "status": "PASS" if passed else bad_status,
                "message": ok_message if passed else bad_message,
            })

        return {"score": min(score, 1.0), "matches": matches}
