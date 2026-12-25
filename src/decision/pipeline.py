from src.decision.engine import DecisionEngine


class CreditDecisionPipeline:
    """Politikaları, model açıklamasını ve karar motorunu sabit bir sırayla çalıştırır."""

    def __init__(self, rag_service, explainer, model):

        self.rag = rag_service
        self.explainer = explainer
        self.model = model

        # decision engine isolated
        self.decision_engine = DecisionEngine()

    # -------------------------
    # MAIN ORCHESTRATION
    # -------------------------
    def run(self, request, X, risk_score):

        # 1. CONTEXT BUILD
        context = self._build_context(request, risk_score)

        # 2. RAG RETRIEVAL
        policies = self.rag.explain(context["query"], k=5)  # beş politikanın hepsi değerlendirilir

        # 3. MODEL EXPLANATION (SHAP)
        explanations = self.explainer.explain(X)

        # 4. POLICY-AWARE DECISION
        decision = self.decision_engine.decide(
            request=request,
            risk_score=risk_score,
            explanations=explanations,
            policies=policies
        )

        # 5. FINAL OUTPUT
        return {
            "decision": {
                "status": decision["decision"],
                "risk_level": decision["risk_level"],
                "reason": decision["reason"]
            },

            "risk_level": decision["risk_level"],
            "triggered_rules": decision["triggered_rules"],
            "matched_policies": decision["matched_policies"],
            "audit": decision,
            "policies": policies,
            "explanations": explanations,
            "confidence": decision["confidence"]
        }
    
    # -------------------------
    # CONTEXT BUILDER
    # -------------------------
    def _build_context(self, request, risk_score):

        return {
            "query":(
                f"credit={request['credit_amount']}, "
                f"income={request['monthly_income'] * 12}, "
                f"employment={request['employment_years']}, "
                f"risk={risk_score}"
            )
        }
