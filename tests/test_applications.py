"""
Giriş, değerlendirme ve kaydetme testleri.

Gerçek veritabanına dokunmaz; geçici bir SQLite dosyası kullanır. PostgreSQL ile
denemek için ayrı, boş bir veritabanının adresini TEST_DATABASE_URL'e yazın.
"""

import os
import uuid
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select, update

from src.config import database
from src.config.tables import applications, create_tables, now, user_sessions

PASSWORD = "deneme-parola"
APPLICATION = dict(
    monthly_income=50000, credit_amount=250000, monthly_payment=10000,
    age=32, education="secondary", marital_status="married",
    household_size=3, children=1, employment_status="employed",
    employment_years=3, housing="rented", owns_home=False, owns_car=False,
    active_loans=2, installments_12m=18, late_installments_12m=2,
)


class FakeEmbedder:
    """Dil modelini indirmeden politika aramasını çalıştırır."""

    def embed(self, text):
        return [1.0, float(len(text) % 7)]

    def embed_batch(self, texts):
        return [self.embed(text) for text in texts]


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    from src.api import app as api
    from src.rag import rag_service

    path = tmp_path_factory.mktemp("db") / "test.db"
    engine = database.make_engine(
        os.getenv("TEST_DATABASE_URL") or f"sqlite:///{path.as_posix()}")
    create_tables(engine)
    database.SessionLocal.configure(bind=engine)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(api, "engine", engine)
        patch.setattr(rag_service, "Embedder", FakeEmbedder)
        with TestClient(api.app) as test_client:
            yield test_client

    database.SessionLocal.configure(bind=database.engine)
    engine.dispose()


def new_user(client):
    email = f"{uuid.uuid4().hex}@example.com"
    body = {"full_name": "Deneme Kişi", "email": email, "password": PASSWORD}
    assert client.post("/auth/register", json=body).status_code == 201
    data = client.post("/auth/login", json={"email": email, "password": PASSWORD}).json()
    return data["user"]["user_id"], {"Authorization": f"Bearer {data['token']}"}


def saved_count():
    with database.SessionLocal() as db:
        return db.scalar(select(func.count()).select_from(applications))


def test_evaluation_needs_no_login_and_saves_nothing(client):
    before = saved_count()
    response = client.post("/predict", json=APPLICATION)
    assert response.status_code == 200
    assert response.json()["decision"]["status"] == "REVIEW"
    assert len(response.json()["matched_policies"]) == 5
    assert saved_count() == before


def test_suggestions_match_a_new_evaluation(client):
    suggestions = client.post("/predict", json=APPLICATION).json()["suggestions"]
    assert suggestions
    for suggestion in suggestions:
        again = client.post("/predict", json={**APPLICATION, **suggestion["changes"]}).json()
        assert again["decision"]["status"] == suggestion["decision"]
        assert again["audit"]["decision_score"] == pytest.approx(suggestion["risk_score"])


def test_simulation_matches_the_real_evaluation(client):
    application = {**APPLICATION, "late_installments_12m": 0, "active_loans": 0,
                   "education": "higher"}
    simulation = client.post("/simulate", json=application).json()
    best = simulation["highest_approved"]

    def evaluate(point):
        return client.post("/predict", json={
            **application, "credit_amount": point["credit_amount"],
            "monthly_payment": point["monthly_payment"]}).json()

    for point in [simulation["current"], best, *simulation["curve"][::10]]:
        result = evaluate(point)
        assert result["decision"]["status"] == point["decision"]
        assert result["audit"]["decision_score"] == point["score"]

    scores = [point["score"] for point in simulation["curve"]]
    assert scores == sorted(scores)
    assert best["decision"] == "APPROVE"
    share = (best["credit_amount"] + 1000) / best["credit_amount"]
    above = {name: best[name] * share for name in ("credit_amount", "monthly_payment")}
    assert (evaluate(above)["decision"]["status"] != "APPROVE"
            or above["monthly_payment"] > application["monthly_income"] / 2
            or evaluate(above)["term"]["over_limit"])


def test_saving_needs_login(client):
    assert client.post("/applications", json=APPLICATION).status_code == 401
    assert client.get("/applications").status_code == 401
    assert client.get("/applications",
                      headers={"Authorization": "Bearer yanlis"}).status_code == 401


def test_user_sees_only_own_saved_results(client):
    _, first = new_user(client)
    _, second = new_user(client)
    number = client.post("/applications", json=APPLICATION, headers=first).json()["application_id"]
    mine = client.get("/applications", headers=first).json()
    assert [a["application_id"] for a in mine] == [number]
    assert mine[0]["application_data"]["credit_amount"] == 250000
    assert mine[0]["assessment_result"]["decision"]["status"] == "REVIEW"
    assert client.get("/applications", headers=second).json() == []


def test_wrong_password_is_rejected(client):
    assert client.post("/auth/login", json={
        "email": "yok@example.com", "password": "x"}).status_code == 401


def test_email_can_register_once(client):
    body = {"full_name": "Deneme", "email": f"{uuid.uuid4().hex}@example.com",
            "password": PASSWORD}
    assert client.post("/auth/register", json=body).status_code == 201
    assert client.post("/auth/register", json=body).status_code == 409


def test_logout_and_expiry_end_the_session(client):
    _, headers = new_user(client)
    assert client.get("/auth/me", headers=headers).status_code == 200
    client.post("/auth/logout", headers=headers)
    assert client.get("/auth/me", headers=headers).status_code == 401

    user_id, headers = new_user(client)
    with database.SessionLocal.begin() as db:
        db.execute(update(user_sessions)
                   .where(user_sessions.c.user_id == user_id)
                   .values(expires_at=now() - timedelta(minutes=1)))
    assert client.get("/auth/me", headers=headers).status_code == 401
