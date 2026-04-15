from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "AI Support Ticket System"
    env: str = "development"
    secret_key: str = "change_me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 120

    database_url: str = "postgresql+psycopg2://postgres:admin%40123@127.0.0.1:5432/ticket_db"

    ai_model_path: str = "app/ai/models/category_model.joblib"
    ai_vectorizer_path: str = "app/ai/models/tfidf_vectorizer.joblib"

    cors_origins: str = "http://localhost:5173"

    ai_sentiment_model_path: str
    
    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value):
        if isinstance(value, list):
            return ",".join(value)
        return value

    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
