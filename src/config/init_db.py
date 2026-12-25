"""
Veritabanı tablolarını hazırlar. API açılırken bunu kendisi yapar;
bu komut yalnızca elle hazırlamak isteyenler içindir:

    python -m src.config.init_db
"""

from src.config.database import engine
from src.config.tables import create_tables

if __name__ == "__main__":
    create_tables(engine)
    print("Veritabanı hazır.")
