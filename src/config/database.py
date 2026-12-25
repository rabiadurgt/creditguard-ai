"""
Veritabanı bağlantısı.

Varsayılan: data/creditguard.db dosyası (SQLite). Kurulum gerektirmez.

PostgreSQL'e geçmek için .env dosyasına şu iki satır yazılır:
    DB_BACKEND=postgresql
    DATABASE_URL=postgresql+psycopg://KULLANICI:PAROLA@localhost:5432/VERITABANI
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SQLITE_PATH = PROJECT_ROOT / "data" / "creditguard.db"

load_dotenv(PROJECT_ROOT / ".env")


def database_url() -> str:

    if os.getenv("DB_BACKEND", "sqlite").strip().lower() != "postgresql":
        return f"sqlite:///{SQLITE_PATH.as_posix()}"

    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError(
            "DB_BACKEND=postgresql seçilmiş ama .env içinde DATABASE_URL yok."
        )
    return url


def make_engine(url: str):

    engine = create_engine(url, pool_pre_ping=True)

    if engine.dialect.name == "sqlite":
        # SQLite, tablolar arası bağları yalnızca istenirse denetler
        @event.listens_for(engine, "connect")
        def _enable_foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys = ON")

    return engine


engine = make_engine(database_url())

SessionLocal = sessionmaker(autoflush=False, bind=engine)
