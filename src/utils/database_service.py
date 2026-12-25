from sqlalchemy import insert, select

from src.config.database import SessionLocal
from src.config.tables import applications, risk_assessments as assessments


def list_user_applications(user_id: int) -> list[dict]:
    """Kişinin kaydettiği değerlendirmeler, en yeni önce."""
    query = (
        select(
            applications.c.application_id,
            applications.c.created_at,
            applications.c.application_data,
            assessments.c.assessment_result,
        )
        .join(assessments, assessments.c.application_id == applications.c.application_id)
        .where(applications.c.user_id == user_id)
        .order_by(applications.c.application_id.desc())
    )
    with SessionLocal() as db:
        return [dict(row) for row in db.execute(query).mappings()]


def save_application_and_assessment(
    application_data: dict,
    assessment_result: dict,
) -> int:
    """
    Başvuru ve risk değerlendirmesini tek işlemde kaydeder.
    Başarılı olursa application_id döndürür.
    """
    with SessionLocal.begin() as db:
        application_id = db.execute(insert(applications).values(
            user_id=application_data["user_id"],
            application_data=application_data["data"],
        )).inserted_primary_key[0]

        db.execute(insert(assessments).values(
            application_id=application_id,
            decision=assessment_result["decision"]["status"],
            risk_score=assessment_result["risk_score"],
            risk_level=assessment_result["risk_level"],
            model_version=assessment_result["meta"]["version"],
            assessment_result=assessment_result,
        ))

        return application_id
