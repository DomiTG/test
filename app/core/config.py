from __future__ import annotations

import os
from pydantic_settings import BaseSettings
from pydantic import field_validator


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://duediligence:duediligence@localhost:5432/duediligence"
    DATA_DIR: str = "/data/sources"
    LOG_LEVEL: str = "INFO"

    # RÚIAN – set when RÚIAN API access is available
    RUIAN_SERVICE_URL: str | None = None
    RUIAN_API_KEY: str | None = None

    # ČÚZK WFS – set when ČÚZK WFS access is available
    CUZK_WFS_URL: str | None = None
    CUZK_WFS_VERSION: str = "2.0.0"

    REPORT_MAX_ZONES: int = 50
    REPORT_MAX_LIMITS: int = 100

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
