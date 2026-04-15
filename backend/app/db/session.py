
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.base import Base          # ✅ IMPORT Base
from app.core.config import get_settings

_engine = None
_SessionLocal = None

def get_engine():
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(settings.database_url, pool_pre_ping=True)
    return _engine

def get_db():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), autoflush=False)
    db = _SessionLocal()
    try:
        yield db
    finally:
        db.close()
