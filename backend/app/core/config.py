from functools import lru_cache
from pathlib import Path
from typing import ClassVar, List, Optional
import os

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings
from pydantic import field_validator, ConfigDict

# Get the absolute path to the backend directory
BACKEND_DIR = Path(__file__).parent.parent.parent
DB_PATH = BACKEND_DIR / "utopiahire.db"


def get_env_files() -> list[str]:
    """
    Determine which .env files to load based on ENVIRONMENT variable.
    Priority: ENVIRONMENT env var > .env file > default (development)
    """
    # Check environment from OS env var first (for production)
    environment = os.getenv("ENVIRONMENT", "development").lower()
    
    env_files = []
    
    # Add environment-specific file first (highest priority)
    if environment == "production":
        env_file_prod = BACKEND_DIR / ".env.production"
        if env_file_prod.exists():
            env_files.append(str(env_file_prod))
    else:
        # Default to development
        env_file_dev = BACKEND_DIR / ".env.development"
        if env_file_dev.exists():
            env_files.append(str(env_file_dev))
    
    # Add fallback to root .env (lowest priority)
    env_file_root = BACKEND_DIR / ".env"
    if env_file_root.exists():
        env_files.append(str(env_file_root))
    
    parent_env = BACKEND_DIR.parent / ".env"
    if parent_env.exists():
        env_files.append(str(parent_env))
    
    return env_files


class Settings(BaseSettings):
    app_name: str = Field(default="UtopiaHire Backend", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    debug: bool = Field(default=True, env="DEBUG")
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8001, env="PORT")
    environment: str = Field(default="development", env="ENVIRONMENT")
    database_url: str = Field(default=f"sqlite+aiosqlite:///{DB_PATH}", env="DATABASE_URL")
    jwt_secret_key: str = Field(default="changeme", env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(
        default=60 * 24, env="JWT_EXPIRE_MINUTES"
    )
    ollama_url: Optional[AnyHttpUrl] = Field(default=None, env="OLLAMA_URL")
    enable_sse: bool = Field(default=False, env="ENABLE_SSE")
    allowed_hosts: List[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://localhost:5174", "http://localhost:4173"],
        env="ALLOWED_HOSTS",
    )
    cors_origins: Optional[str] = Field(default=None, env="CORS_ORIGINS")
    supabase_url: Optional[AnyHttpUrl] = Field(default=None, env="SUPABASE_URL")
    supabase_anon_key: Optional[str] = Field(default=None, env="SUPABASE_ANON_KEY")
    smtp_server: Optional[str] = Field(default=None, env="SMTP_SERVER")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    smtp_username: Optional[str] = Field(default=None, env="SMTP_USERNAME")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    from_email: Optional[str] = Field(default=None, env="FROM_EMAIL")
    redis_url: Optional[str] = Field(default=None, env="REDIS_URL")
    redis_cache_ttl: int = Field(default=3600, env="REDIS_CACHE_TTL")
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    huggingface_api_key: Optional[str] = Field(default=None, env="HUGGINGFACE_API_KEY")
    interview_generation_model: Optional[str] = Field(default=None, env="INTERVIEW_GENERATION_MODEL")
    resume_review_model: Optional[str] = Field(default=None, env="RESUME_REVIEW_MODEL")
    project_recommendation_model: Optional[str] = Field(default=None, env="PROJECT_RECOMMENDATION_MODEL")
    interview_ai_enabled: bool = Field(default=True, env="INTERVIEW_AI_ENABLED")
    interview_ai_required: bool = Field(default=False, env="INTERVIEW_AI_REQUIRED")
    rate_limit_requests_per_minute: int = Field(default=60, env="RATE_LIMIT_REQUESTS_PER_MINUTE")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="text", env="LOG_FORMAT")
    max_upload_size: int = Field(default=10_485_760, env="MAX_UPLOAD_SIZE")
    allowed_file_types: List[str] = Field(default_factory=lambda: ["pdf", "docx", "txt"], env="ALLOWED_FILE_TYPES")
    job_feed_regions: List[str] = Field(
        default_factory=lambda: ["Africa", "MENA", "Remote"], env="JOB_FEED_REGIONS"
    )
    job_feed_limit: int = Field(default=40, env="JOB_FEED_LIMIT")
    job_feed_admin_emails: List[str] = Field(default_factory=list, env="JOB_FEED_ADMIN_EMAILS")

    model_config = ConfigDict(
        env_file=get_env_files(),
        env_file_encoding="utf-8",
        extra="ignore",  # Ignore extra fields in .env files
    )

    _valid_log_levels: ClassVar[List[str]] = [
        "CRITICAL",
        "ERROR",
        "WARNING",
        "INFO",
        "DEBUG",
        "NOTSET",
    ]
    
    def model_post_init(self, __context) -> None:
        """Validate configuration after initialization"""
        self._validate_production_settings()
        self._validate_database_url()
    
    def _validate_production_settings(self):
        """Ensure production environment has secure settings"""
        if self.environment.lower() == "production":
            # Reject SQLite in production
            if "sqlite" in self.database_url.lower():
                raise ValueError(
                    "SQLite is not allowed in production. "
                    "Please use PostgreSQL via DATABASE_URL environment variable."
                )
            
            # Ensure DEBUG is False in production
            if self.debug:
                raise ValueError("DEBUG must be False in production environment")
            
            # Ensure JWT secret is not default
            if self.jwt_secret_key in ["changeme", "dev-secret-key-change-in-production-12345678901234567890"]:
                raise ValueError(
                    "JWT_SECRET_KEY must be set to a secure random value in production. "
                    "Generate one with: openssl rand -hex 32"
                )
    
    def _validate_database_url(self):
        """Validate database URL format"""
        if not self.database_url:
            raise ValueError("DATABASE_URL is required")
        
        # Ensure SQLite uses absolute path or is in development
        if "sqlite" in self.database_url.lower():
            if self.environment.lower() != "development":
                raise ValueError("SQLite is only allowed in development environment")


    @field_validator("allowed_hosts", mode="before")
    def parse_allowed_hosts(cls, v):
        if v is None:
            return ["http://localhost:5173", "http://localhost:4173"]
        if isinstance(v, str):
            # tolerate JSON-like list or plain csv
            if v.strip().startswith("["):
                try:
                    import json
                    parsed = json.loads(v)
                    if isinstance(parsed, list):
                        return [str(item).strip() for item in parsed if str(item).strip()]
                except Exception:
                    pass
            return [item.strip() for item in v.split(",") if item.strip()]
        return v

    @field_validator("resume_review_model", mode="before")
    def validate_resume_review_model(cls, v):
        if isinstance(v, str):
            candidate = v.strip()
            return candidate or None
        return v

    @field_validator("log_level", mode="after")
    def validate_log_level(cls, v):
        upper_level = v.upper()
        if upper_level not in cls._valid_log_levels:
            raise ValueError(
                f"log_level must be one of {', '.join(cls._valid_log_levels)}"
            )
        return upper_level

    @field_validator("cors_origins", mode="before")
    def parse_cors_origins(cls, v):
        if not v:
            return None
        if isinstance(v, str):
            return ",".join([item.strip() for item in v.split(",")])
        return v

    @field_validator("allowed_file_types", mode="before")
    def parse_allowed_file_types(cls, v):
        if v is None:
            return ["pdf", "docx", "txt"]
        if isinstance(v, str):
            if v.strip().startswith("["):
                try:
                    import json
                    parsed = json.loads(v)
                    if isinstance(parsed, list):
                        return [str(item).strip() for item in parsed if str(item).strip()]
                except Exception:
                    pass
            return [item.strip() for item in v.split(",") if item.strip()]
        return v

    @field_validator("job_feed_regions", mode="before")
    def parse_job_feed_regions(cls, value):
        if value is None:
            return ["Africa", "MENA", "Remote"]
        if isinstance(value, str):
            if value.strip().startswith("["):
                try:
                    import json

                    parsed = json.loads(value)
                    if isinstance(parsed, list):
                        return [str(item).strip() for item in parsed if str(item).strip()]
                except Exception:
                    pass
            return [item.strip() for item in value.split(",") if item.strip()]
        return value

    @field_validator("job_feed_admin_emails", mode="before")
    def parse_job_feed_admin_emails(cls, value):
        if value is None:
            return []
        if isinstance(value, str):
            if value.strip().startswith("["):
                try:
                    import json

                    parsed = json.loads(value)
                    if isinstance(parsed, list):
                        return [str(item).strip().lower() for item in parsed if str(item).strip()]
                except Exception:
                    pass
            return [item.strip().lower() for item in value.split(",") if item.strip()]
        return [str(item).strip().lower() for item in value]


@lru_cache
def get_settings() -> Settings:
    return Settings()
