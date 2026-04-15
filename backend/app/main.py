from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.api.v1.router import api_router
from app.api.v1 import chat

# ✅ Import base so models are loaded
import app.db.base

from app.db.session import Base, get_engine
from app.db.migrations import run_startup_migrations

from dotenv import load_dotenv
from pathlib import Path

# ✅ Explicitly load .env from backend root
env_path = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(dotenv_path=env_path)


# ✅ CREATE SETTINGS FIRST
settings = get_settings()

# ✅ CREATE FASTAPI APP
app = FastAPI(title=settings.app_name)

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ Startup
@app.on_event("startup")
def on_startup():
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    run_startup_migrations(engine)

# ✅ Health check
@app.get("/health")
def health():
    return {"status": "ok"}

# ✅ ROUTERS (ORDER IS IMPORTANT)
app.include_router(api_router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])
