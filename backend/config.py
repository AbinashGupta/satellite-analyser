"""Backend configuration."""

from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: List[str] = ["http://localhost:3000"]

    # WebSocket settings
    ws_heartbeat_interval: int = 30
    ws_timeout: int = 3600  # 1 hour for long analyses

    # Job settings (for bulk)
    max_concurrent_jobs: int = 3
    job_timeout: int = 7200  # 2 hours

    # Inherit from existing config.yaml
    config_file: str = "config.yaml"

    class Config:
        """Pydantic config."""

        env_file = ".env"
        extra = "ignore"  # Ignore extra fields from environment


settings = Settings()

