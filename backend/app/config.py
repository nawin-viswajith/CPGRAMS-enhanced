from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".env"), extra="ignore")

    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    azure_api_key: str | None = None
    azure_endpoint: str | None = None
    azure_api_version: str = "2024-12-01-preview"
    azure_deployment_name: str | None = None

    jwt_secret: str = "dev-only-insecure-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_ttl_minutes: int = 10
    idle_session_timeout_minutes: int = 60
    absolute_session_lifetime_hours: int = 12

    database_url: str = f"sqlite:///{BASE_DIR / 'cpgrams.db'}"

    frontend_origin: str = "http://localhost:3000"

    environment: str = "development"
    cookie_secure: bool = False

    upload_dir: Path = BASE_DIR / "uploads"

    @property
    def ai_enabled(self) -> bool:
        return bool(self.openai_api_key) or bool(
            self.azure_api_key and self.azure_endpoint and self.azure_deployment_name
        )

    @property
    def uses_azure_openai(self) -> bool:
        return bool(self.azure_api_key and self.azure_endpoint and self.azure_deployment_name)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    return settings
