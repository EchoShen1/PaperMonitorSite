from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Telegram Bot
    telegram_bot_token: str
    telegram_bot_username: str = "TrenderLinkBot"

    # LLM Configuration
    llm_base_url: str
    llm_api_key: str
    llm_model_id: str

    # Database
    database_url: str = "sqlite:///./database/papers.db"

    # JWT Authentication
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 10080  # 7 days

    # FastAPI
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Scheduler
    scraper_interval_hours: int = 6

    class Config:
        env_file = "../.env"
        case_sensitive = False


# Global settings instance
settings = Settings()
