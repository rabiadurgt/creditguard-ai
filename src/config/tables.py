"""Veritabanı tabloları. SQLite ve PostgreSQL ile aynı biçimde çalışır."""

from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    Text,
)
from sqlalchemy.types import TypeDecorator

metadata = MetaData()


def now():
    return datetime.now(timezone.utc)


class UTCDateTime(TypeDecorator):
    """SQLite saat dilimini saklamaz; okurken UTC olduğunu ekler."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        return value.astimezone(timezone.utc) if value else value

    def process_result_value(self, value, dialect):
        if value is not None and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


users = Table(
    "users", metadata,
    Column("user_id", Integer, primary_key=True),
    Column("full_name", String(100), nullable=False),
    Column("email", String(320), nullable=False, unique=True),
    Column("password_hash", Text, nullable=False),
    Column("created_at", UTCDateTime, nullable=False, default=now),
)

# Açık oturumlar. Anahtarın kendisi değil, özeti saklanır.
user_sessions = Table(
    "user_sessions", metadata,
    Column("token_hash", String(64), primary_key=True),
    Column("user_id", ForeignKey("users.user_id"), nullable=False),
    Column("expires_at", UTCDateTime, nullable=False),
)

# Kaydedilen değerlendirmeler
applications = Table(
    "applications", metadata,
    Column("application_id", Integer, primary_key=True),
    Column("user_id", ForeignKey("users.user_id"), nullable=False, index=True),
    Column("application_data", JSON, nullable=False),
    Column("created_at", UTCDateTime, nullable=False, default=now),
)

risk_assessments = Table(
    "risk_assessments", metadata,
    Column("application_id", ForeignKey("applications.application_id"), primary_key=True),
    Column("decision", String(10), nullable=False),
    Column("risk_score", Float, nullable=False),
    Column("risk_level", String(20), nullable=False),
    Column("model_version", String(50), nullable=False),
    Column("assessment_result", JSON, nullable=False),
)


def create_tables(engine):
    """Eksik tabloları oluşturur. Var olan tablolara ve kayıtlara dokunmaz."""
    metadata.create_all(engine)
