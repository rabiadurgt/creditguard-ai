from typing import Dict


class ReasonGenerator:

    SUMMARY = {
        "APPROVE": "The pre-assessment result is positive.",
        "REVIEW": "The result is borderline, between positive and negative.",
        "REJECT": "The pre-assessment result is negative.",
    }

    def generate(
        self,
        decision: str,
        risk_score: float,
        business_result: Dict,
        policy_result: Dict
    ) -> str:

        sections = [
            f"{self.SUMMARY[decision]} "
            f"Estimated probability of payment difficulty: {risk_score * 100:.1f}%."
        ]

        matches = policy_result.get("matches", [])

        groups = {
            # Tetiklenen kuralların hepsi risk ekler
            "Points of concern:":
                [r.message for r in business_result.get("rules", [])],
            "Positive points:":
                [m["message"] for m in matches if m["status"] == "PASS"],
        }

        for title, items in groups.items():
            if items:
                sections += ["", title, *(f"• {item}" for item in items)]

        return "\n".join(sections)
