"""Application configuration and grading policy settings."""

from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _parse_bool(value: str | None, default: bool = False) -> bool:
    """Convert environment string values to booleans safely."""
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Central configuration loaded from environment variables."""

    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-only-change-in-production")
    FLASK_DEBUG: bool = _parse_bool(os.getenv("FLASK_DEBUG"), default=False)
    APP_HOST: str = os.getenv("APP_HOST", "127.0.0.1")
    APP_PORT: int = int(os.getenv("APP_PORT", "5000"))

    # Database settings ('mysql' is primary; 'sqlite' supports zero-setup tests)
    DB_BACKEND: str = os.getenv("DB_BACKEND", "mysql").strip().lower()
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str = os.getenv("DB_NAME", "student_analytics_db")

    SQLITE_DB_PATH: str = os.getenv(
        "SQLITE_DB_PATH",
        str(BASE_DIR / "database" / "student_analytics.db"),
    )

    # Configurable academic grading policy
    PASS_PERCENTAGE: float = float(os.getenv("PASS_PERCENTAGE", "40.0"))
    IMPROVEMENT_THRESHOLD: float = float(os.getenv("IMPROVEMENT_THRESHOLD", "50.0"))

    # Ordered from highest minimum percentage to lowest
    GRADE_SCALE: list[tuple[float, str]] = [
        (90.0, "A+"),
        (80.0, "A"),
        (70.0, "B+"),
        (60.0, "B"),
        (50.0, "C"),
        (40.0, "D"),
        (0.0, "F"),
    ]
