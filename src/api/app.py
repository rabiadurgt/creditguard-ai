import torch

from fastapi import Depends, FastAPI
from fastapi.encoders import jsonable_encoder
from contextlib import asynccontextmanager
import lightgbm as lgb
import time

from src.api.auth import current_user, router as auth_router
from src.config.database import engine
from src.config.tables import create_tables
from src.customer.features import FEATURES, from_application
from src.customer.schema import CustomerApplication
from src.customer.simulator import simulate
from src.customer.suggestions import suggest
from src.customer.term import term
from src.explainability.shap_explainer import SHAPExplainer
from src.rag.rag_service import RAGService
from src.agent.agent import CreditAgent
from src.utils.database_service import (
    list_user_applications,
    save_application_and_assessment,
)

# -------------------------
# GLOBAL STATE
# -------------------------
rag = None
explainer = None
model = None
agent = None


# -------------------------
# LIFESPAN
# -------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):

    global rag, explainer, model, agent

    # Eksik tabloları oluşturur, kayıtlara dokunmaz
    create_tables(engine)

    # -------------------------
    # LOAD MODEL (python -m src.customer.train ile üretilir)
    # -------------------------
    model = lgb.Booster(model_file="artifacts/models/customer_model.txt")

    if model.feature_name() != list(FEATURES):
        raise RuntimeError(
            "The model does not match the feature list. Retrain the model."
        )

    # -------------------------
    # RAG
    # -------------------------
    rag = RAGService()

    # -------------------------
    # SHAP
    # -------------------------
    explainer = SHAPExplainer(model)

    # -------------------------
    # AGENT
    # -------------------------
    agent = CreditAgent(
        rag_service=rag,
        explainer=explainer,
        model=model
    )

    print("🚀 CreditGuard AI initialized")

    yield

    print("🛑 System shutdown")


# -------------------------
# FASTAPI APP
# -------------------------
app = FastAPI(
    title="CreditGuard AI API",
    lifespan=lifespan
)

# Authentication endpoints
app.include_router(auth_router)


# -------------------------
# HEALTH CHECK
# -------------------------
@app.get("/")
def health():
    return {
        "status": "ok",
        "message": "CreditGuard AI is running"
    }


# -------------------------
# PREDICT ENDPOINT
# -------------------------
def score(application: dict, policies: list[dict]) -> dict:
    """Modeli, kuralları ve politikaları nedenler olmadan yeniden çalıştırır."""
    risk = float(model.predict(from_application(application))[0])
    return agent.decision_engine.decide(application, risk, [], policies)


def evaluate(request: CustomerApplication) -> dict:

    start_time = time.perf_counter()
    raw_request = request.model_dump()

    # 1. Form bilgilerini model özelliklerine çevir
    X = from_application(raw_request)

    # 2. Tahmin
    probability = float(model.predict(X)[0])

    # 3. Kurallar, politikalar ve karar
    agent_result = agent.run(
        raw_request,
        X,
        probability
    )

    response_time_ms = (
        time.perf_counter() - start_time
    ) * 1000

    # 4. Neyin sonucu iyileştireceğini yeniden hesaplayarak bul
    def rescore(changed: dict) -> tuple[str, float]:
        result = score(changed, agent_result["policies"])
        return result["decision"], result["decision_score"]

    suggestions = suggest(raw_request, rescore)

    # ===============================
    # DEBUG
    # ===============================
    print("\n========== DECISION DEBUG ==========")
    print(f"Model Score     : {probability:.4f}")
    print(f"Business Score  : {agent_result['audit']['business_score']:.4f}")
    print(f"Policy Score    : {agent_result['audit']['policy_score']:.4f}")
    print(f"Final Score     : {agent_result['audit']['final_score']:.4f}")
    print(f"Decision        : {agent_result['decision']['status']}")
    print("====================================\n")

    response = {
        "risk_score": probability,
        "risk_level": agent_result["risk_level"],
        "decision": agent_result["decision"],
        "confidence": agent_result["confidence"],
        "response_time_ms": round(response_time_ms, 2),

        "triggered_rules": agent_result["triggered_rules"],
        "matched_policies": agent_result["matched_policies"],
        "audit": agent_result["audit"],

        "explanations": agent_result["explanations"],
        "policies": agent_result["policies"],
        "suggestions": suggestions,
        "term": term(request.credit_amount, request.monthly_payment),

        "meta": {
            "model": "LightGBM (customer model)",
            "rag": "FAISS + MiniLM",
            "agent": "Hybrid Credit Decision Agent",
            "version": "3.0.0"
        }
    }

    return jsonable_encoder(response)


@app.post("/predict")
def predict(request: CustomerApplication):
    """Giriş gerektirmez, hiçbir şey kaydetmez."""
    return evaluate(request)


@app.post("/simulate")
def simulate_credit(request: CustomerApplication):
    """Tutara göre risk eğrisi ve olumlu sonuç veren en yüksek tutar. Kaydetmez."""
    application = request.model_dump()
    probability = float(model.predict(from_application(application))[0])
    policies = agent.run(
        application, from_application(application), probability)["policies"]

    def rescore(changed: dict) -> tuple[str, float]:
        result = score(changed, policies)
        return result["decision"], result["decision_score"]

    return simulate(application, rescore)


@app.get("/applications")
def my_applications(user: dict = Depends(current_user)):
    return list_user_applications(user["user_id"])


@app.post("/applications", status_code=201)
def create_application(
    request: CustomerApplication,
    user: dict = Depends(current_user),
):
    """Başvuruyu değerlendirir ve gerekçesiyle birlikte kaydeder."""
    result = evaluate(request)

    result["application_id"] = save_application_and_assessment(
        {"user_id": user["user_id"], "data": request.model_dump()},
        result,
    )

    return result


# -------------------------
# POLICY + RAG ENDPOINT
# -------------------------
@app.post("/policy-explain")
def explain_policy(request: CustomerApplication):

    data = request.model_dump()
    prob = model.predict(from_application(data))[0]

    query = (
        f"Credit risk assessment: "
        f"income {data['monthly_income'] * 12}, "
        f"credit {data['credit_amount']}, "
        f"employment {data['employment_years']}"
    )

    explanations = rag.explain(query)

    return {
        "risk_score": float(prob),
        "explanations": explanations,
        "meta": {
            "retrieval": "RAG-policy-system"
        }
    }


@app.get("/health")
def health_status():
    return {
        "status": "healthy"
    }
