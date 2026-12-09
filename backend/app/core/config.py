import os
from pathlib import Path
from typing import Union
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator

BASE_DIR = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "AI-Based Flaky Test Detection System"
    API_V1_STR: str = "/api"
    
    # Database (PostgreSQL only)
    DATABASE_URL: str = Field(
        default="postgresql://timetable_user:avishek@127.0.0.1:5433/flaky_test_db",
        description="PostgreSQL connection string"
    )
    
    # Storage
    STORAGE_DIR: str = str(BASE_DIR / "storage")
    UPLOAD_DIR: str = str(BASE_DIR / "storage" / "uploads")
    EXTRACTED_DIR: str = str(BASE_DIR / "storage" / "extracted")
    REPORTS_DIR: str = str(BASE_DIR / "storage" / "reports")
    
    MAX_UPLOAD_SIZE_MB: int = 100
    
    # Testing & Repetitions
    DEFAULT_REPETITIONS: int = 10
    ALLOWED_REPETITIONS: list[int] = [5, 10, 20]
    DEFAULT_TIMEOUT_SECONDS: int = 60
    MAX_TEST_EXECUTION_TIMEOUT: int = 300
    
    # Docker
    DOCKER_ENABLED: bool = True
    DOCKER_PYTHON_IMAGE: str = "flaky-runner-python:latest"
    DOCKER_NODE_IMAGE: str = "flaky-runner-node:latest"
    
    # CORS
    ALLOWED_ORIGINS: Union[list[str], str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "*"
    ]

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, list[str]]) -> list[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return ["*"]

    class Config:
        env_file = [str(BASE_DIR / ".env"), str(BASE_DIR / "backend" / ".env"), ".env"]
        extra = "allow"

settings = Settings()

# Ensure storage directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.EXTRACTED_DIR, exist_ok=True)
os.makedirs(settings.REPORTS_DIR, exist_ok=True)
