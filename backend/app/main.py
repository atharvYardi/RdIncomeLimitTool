from app.paths import ensure_tool_on_path

ensure_tool_on_path()

import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import config
from app.api.routes import branding, buildings, county, help, package, rent, session, voyager
from app.errors import register_error_handlers

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL, logging.INFO),
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)

app = FastAPI(
    title="RD Income Limit Package Generator API",
    version="1.0.0",
    docs_url="/docs" if config.ENABLE_DOCS else None,
    redoc_url=None,
    openapi_url="/openapi.json" if config.ENABLE_DOCS else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-Session-Id"],
    expose_headers=["Content-Disposition", "X-Package-Filename", "X-Package-Warnings"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    if request.url.path.startswith("/api/"):
        response.headers.setdefault("Cache-Control", "no-store")
    return response


register_error_handlers(app)

app.include_router(session.router, prefix="/api")
app.include_router(buildings.router, prefix="/api")
app.include_router(county.router, prefix="/api")
app.include_router(voyager.router, prefix="/api")
app.include_router(rent.router, prefix="/api")
app.include_router(package.router, prefix="/api")
app.include_router(help.router, prefix="/api")
app.include_router(branding.router, prefix="/api")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


if config.SERVE_FRONTEND:
    _dist = Path(config.FRONTEND_DIST)
    if _dist.is_dir():
        app.mount("/", StaticFiles(directory=_dist, html=True), name="frontend")
    else:
        logging.getLogger(__name__).warning("RD_INCOME_SERVE_FRONTEND is on but %s does not exist", _dist)