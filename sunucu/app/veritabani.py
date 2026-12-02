from collections.abc import Generator
from sqlalchemy import create_engine, event, FallbackAsyncAdaptedQueuePool
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.ayarlar import ayarlar

connect_args = {"check_same_thread": False} if ayarlar.database_url.startswith("sqlite") else {}

engine = create_engine(ayarlar.database_url, connect_args=connect_args)

@event.listens_for(engine, "connect")
def _sqlite_fk_aktif_et(dbapi_connection, connection_record):
    if ayarlar.database_url.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys= ON")
        cursor.close()

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

class Base(DeclarativeBase):
    pass

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()