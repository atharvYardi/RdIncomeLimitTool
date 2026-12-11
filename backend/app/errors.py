"""Uniform, safe error responses for the RD API."""

from __future__ import annotations

import logging
import re
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger("app.errors")

_FILE_LINE = re.compile(r"(?mi)^\s*File:.*$")
_WIN_PATH = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/][^\s'\"<>|]*")


def safe_message(text: str, limit: int = 600) -> str:
    t = _FILE_LINE.sub("", text or "")
    t = _WIN_PATH.sub("<path>", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    return t[:limit] if len(t) > limit else t


def _json(status: int, detail: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"detail": detail})


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(OSError)
    async def _os_error(request: Request, exc: OSError) -> JSONResponse:
        ref = uuid.uuid4().hex[:8]
        logger.error("[%s] %s %s -> %s: %s", ref, request.method, request.url.path, type(exc).__name__, exc)
        msg = safe_message(str(exc)) or "A required file could not be read."
        return _json(503, f"{msg} (ref {ref})")

    @app.exception_handler(RuntimeError)
    async def _runtime(request: Request, exc: RuntimeError) -> JSONResponse:
        ref = uuid.uuid4().hex[:8]
        logger.error("[%s] %s %s -> %s", ref, request.method, request.url.path, exc)
        msg = safe_message(str(exc)) or "The operation could not be completed."
        return _json(503, f"{msg} (ref {ref})")

    @app.exception_handler(Exception)
    async def _unexpected(request: Request, exc: Exception) -> JSONResponse:
        ref = uuid.uuid4().hex[:8]
        logger.exception("[%s] Unhandled error on %s %s", ref, request.method, request.url.path, exc_info=exc)
        return _json(
            500,
            f"Unexpected server error (ref {ref}). Please try again; if it persists, contact support with this reference.",
        )