from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openrouter_api_key: str

    writer_model: str
    revisor_model: str
    adult_model: str

    pipeline_mode: str = "single_model"

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "wan_shi_tong"

    jwt_secret: str = "change-this-secret-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7
    venice_api_key: str = ""
    venice_fallback_model: str = "venice/venice-uncensored"
    trinity_fallback_timeout_seconds: int = 35

    host: str = "127.0.0.1"
    port: int = 8000
    frontend_url: str = "http://localhost:3000,http://localhost:3001"

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parent.parent / ".env"),
        case_sensitive=False,
        extra="ignore",
        protected_namespaces=(),
    )

    @property
    def cors_origins(self) -> List[str]:
        return [url.strip() for url in self.frontend_url.split(",") if url.strip()]


settings = Settings()
