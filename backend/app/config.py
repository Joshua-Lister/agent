"""
Configuration management using Pydantic Settings
"""
from typing import List, Dict, Any
from pydantic_settings import BaseSettings
from pydantic import Field, validator
import json


class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "Adaptive Feedback Agent"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_URL: str = Field(
        default="postgresql+asyncpg://feedbackagent:feedbackpass@db:5432/feedbackagent_db"
    )
    DATABASE_URL_SYNC: str = Field(
        default="postgresql://feedbackagent:feedbackpass@db:5432/feedbackagent_db"
    )

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # LLM Configuration
    LLM_PROVIDER: str = "claude"  # "claude" or "local"
    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = "claude-3-sonnet-20240229"
    LOCAL_LLM_URL: str = "http://localhost:11434"
    LOCAL_LLM_MODEL: str = "llama2"
    OPENAI_API_KEY: str = ""

    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
    ]

    # File Storage
    UPLOAD_DIR: str = "/tmp/feedback_uploads"
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB

    # Business Configuration Defaults
    DEFAULT_PRIORITIZATION_WEIGHTS: Dict[str, float] = {
        "business_alignment": 0.4,
        "frequency": 0.3,
        "impact": 0.2,
        "urgency": 0.1
    }

    # Automation Settings
    AUTO_GENERATE_CODE: bool = True
    AUTO_DRAFT_LETTERS: bool = True
    REQUIRE_APPROVAL: bool = True
    MAX_RETRIES: int = 3

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    @validator("CORS_ORIGINS", pre=True)
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    @validator("DEFAULT_PRIORITIZATION_WEIGHTS", pre=True)
    def parse_weights(cls, v):
        if isinstance(v, str):
            return json.loads(v)
        return v

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
