from functools import lru_cache
from typing import List, Optional

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "AccrediFlow"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_SECRET_KEY: str = "change-me-in-production-at-least-32-chars!!"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    # API
    API_V1_PREFIX: str = "/api/v1"
    BACKEND_PORT: int = 8000

    # MongoDB
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "accredflow"
    MONGODB_MAX_CONNECTIONS: int = 10
    MONGODB_MIN_CONNECTIONS: int = 1

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CELERY_BROKER: str = "redis://localhost:6379/1"
    REDIS_CELERY_BACKEND: str = "redis://localhost:6379/2"
    REDIS_CACHE_TTL: int = 300

    # JWT
    JWT_SECRET_KEY: str = "change-me-jwt-secret-in-production!!"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # SMTP
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_USE_TLS: bool = True
    EMAIL_FROM: str = "noreply@accredflow.com"
    EMAIL_FROM_NAME: str = "AccrediFlow"

    # Frontend URL
    FRONTEND_URL: str = "http://localhost:3000"

    # Token Settings
    TOKEN_EXPIRY_DAYS_STUDENT: int = 30
    TOKEN_EXPIRY_DAYS_ALUMNI: int = 60
    TOKEN_EXPIRY_DAYS_EXTERNAL: int = 90

    # Attainment Defaults
    DIRECT_ATTAINMENT_WEIGHT: float = 0.8
    INDIRECT_ATTAINMENT_WEIGHT: float = 0.2
    DEFAULT_TARGET_PERCENTAGE: float = 60.0

    # AI
    AI_PROVIDER: str = "disabled"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-pro"

    # File Storage
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 10

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 100
    RATE_LIMIT_AUTH_PER_MINUTE: int = 10

    # Celery
    CELERY_WORKER_CONCURRENCY: int = 4

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    # Integration URLs
    ACADEMIC_MODULE_URL: str = "http://localhost:8001"
    STUDENT_MODULE_URL: str = "http://localhost:8002"
    FACULTY_MODULE_URL: str = "http://localhost:8003"
    ALUMNI_MODULE_URL: str = "http://localhost:8004"
    PLACEMENT_MODULE_URL: str = "http://localhost:8005"
    MOU_MODULE_URL: str = "http://localhost:8006"
    EVENT_MODULE_URL: str = "http://localhost:8007"
    INTEGRATION_API_KEY: str = "shared-internal-key"
    INTEGRATION_TIMEOUT_SECONDS: int = 10

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_allowed_origins(cls, v: str) -> str:
        return v

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def feedback_public_url(self) -> str:
        return f"{self.FRONTEND_URL}/feedback"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
