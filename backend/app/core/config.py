# Copyright (c) 2026 Anslen
# Licensed under the MIT License. See LICENSE file in the project root for full license information.

from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables."""

    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "InterviewCheater"
    PROJECT_DESCRIPTION: str = "AI-Powered Interview Assistant System"

    # LLM Configuration (OpenAI-compatible API)
    # Supports OpenAI, DeepSeek, or any OpenAI-compatible API
    # All credentials are loaded from environment variables (.env file)
    # SECURITY: These are never accepted from API requests or external input
    BASE_URL: str = (
        "https://api.openai.com/v1"  # OpenAI API base URL (override in .env for other providers)
    )
    API_KEY: str = ""  # API key from environment (required)
    MODEL: str = "gpt-4-turbo"  # Model name (e.g., gpt-4, gpt-3.5-turbo, deepseek-chat)

    # Database
    DATABASE_URL: str = "sqlite:///./test.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB

    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    SECRET_KEY: str = ""

    # Dashscope Configuration
    DASHSCOPE_API_KEY: str = ""
    DASHSCOPE_BASE_URL: str = ""
    DASHSCOPE_MODEL: str = "paraformer-realtime-v1"

    # CORS Configuration
    ALLOWED_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8000",
    ]

    # Logging
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = True

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"

    def __init__(self, **data):
        super().__init__(**data)
        # Warn if using insecure defaults
        if not self.SECRET_KEY:
            if not self.is_production:
                import secrets

                self.SECRET_KEY = secrets.token_urlsafe(32)
            else:
                raise ValueError("SECRET_KEY must be set in production environment")
        if self.is_production and self.DEBUG:
            raise ValueError("DEBUG must be False in production environment")

    @property
    def uploads_path(self) -> Path:
        """Get uploads directory path."""
        path = Path(self.UPLOAD_DIR)
        path.mkdir(parents=True, exist_ok=True)
        return path


settings = Settings()
