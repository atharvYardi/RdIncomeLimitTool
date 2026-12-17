"""Runtime configuration for the RD Income Limit web API."""

from __future__ import annotations

import os
from pathlib import Path

_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
if _ENV_FILE.is_file():
    try:
        from dotenv import load_dotenv

        load_dotenv(_ENV_FILE)
    except ImportError:
        pass


def _int(name: str, default: int, minimum: int = 1) -> int:
    try:
        return max(minimum, int(os.environ.get(name, default)))
    except (TypeError, ValueError):
        return default


def _csv(name: str, default: str) -> list[str]:
    raw = os.environ.get(name, default)
    return [p.strip() for p in raw.split(",") if p.strip()]


def _flag(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


ENVIRONMENT = os.environ.get("RD_INCOME_ENV", "development").strip().lower()
IS_PRODUCTION = ENVIRONMENT == "production"
LOG_LEVEL = os.environ.get("RD_INCOME_LOG_LEVEL", "INFO").strip().upper()

CORS_ORIGINS = _csv(
    "RD_INCOME_CORS_ORIGINS",
    "http://localhost:4200,http://127.0.0.1:4200,"
    "http://localhost:4211,http://127.0.0.1:4211",
)

MAX_UPLOAD_FILES = _int("RD_INCOME_MAX_UPLOAD_FILES", 200)
MAX_UPLOAD_FILE_MB = _int("RD_INCOME_MAX_UPLOAD_FILE_MB", 50)
MAX_UPLOAD_TOTAL_MB = _int("RD_INCOME_MAX_UPLOAD_TOTAL_MB", 250)
SESSION_TTL_MINUTES = _int("RD_INCOME_SESSION_TTL_MIN", 480)
MAX_SESSIONS = _int("RD_INCOME_MAX_SESSIONS", 200)

SERVE_FRONTEND = _flag("RD_INCOME_SERVE_FRONTEND", False)
FRONTEND_DIST = Path(
    os.environ.get("RD_INCOME_FRONTEND_DIST", "")
    or Path(__file__).resolve().parents[2] / "frontend" / "dist" / "rd-income-limit-web" / "browser"
)

ENABLE_DOCS = _flag("RD_INCOME_ENABLE_DOCS", not IS_PRODUCTION)