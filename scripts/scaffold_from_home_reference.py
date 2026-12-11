"""
One-time scaffold: read angular-home-rent-tool (read-only) and write angular-rd-income-tool.
Does not modify the HOME reference project.
"""
from __future__ import annotations

import shutil
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parents[2]
HOME = WORKSPACE / "angular-home-rent-tool"
RD = WORKSPACE / "angular-rd-income-tool"

COPY_REL = [
    "backend/requirements.txt",
    "backend/app/__init__.py",
    "backend/app/api/__init__.py",
    "backend/app/adapters/__init__.py",
    "backend/app/models/__init__.py",
    "backend/app/services/__init__.py",
    "backend/app/api/routes/__init__.py",
    "backend/app/api/routes/session.py",
    "backend/app/api/routes/county.py",
    "backend/app/api/routes/voyager.py",
    "backend/app/api/routes/rent.py",
    "backend/app/api/routes/package.py",
    "backend/app/api/routes/buildings.py",
    "backend/app/api/routes/help.py",
    "backend/app/api/deps.py",
    "backend/app/services/session_store.py",
    "backend/app/models/schemas.py",
    "backend/app/adapters/rows.py",
    "backend/app/adapters/desktop_messages.py",
    "frontend/package.json",
    "frontend/angular.json",
    "frontend/tsconfig.json",
    "frontend/tsconfig.app.json",
    "frontend/proxy.conf.json",
    "frontend/src/main.ts",
    "frontend/src/app/app.config.ts",
    "frontend/src/app/app.component.html",
    "frontend/src/app/api.service.ts",
    "frontend/src/app/models.ts",
    "frontend/src/app/help-manual.component.ts",
    "frontend/src/app/help-manual.component.html",
    "frontend/src/app/help-manual.component.scss",
    "frontend/src/app/app.component.scss",
    "frontend/src/styles.scss",
    "frontend/src/app/yardi-logo.ts",
    "pytest.ini",
    "tests/test_api_smoke.py",
    "tests/test_api_manual.py",
    "scripts/npm-start.bat",
    "scripts/stop.bat",
    "scripts/ensure-node.bat",
    ".gitignore",
]

TEXT_SUFFIX = {".py", ".ts", ".html", ".scss", ".json", ".bat", ".md", ".example", ".ini"}


def transform(text: str, relpath: str) -> str:
    t = text
    t = t.replace("home_rent_tool", "rd_income_tool")
    t = t.replace("HomeRentWorkflow", "RdIncomeWorkflow")
    t = t.replace("MasterRentService", "MasterIncomeService")
    t = t.replace("home_rent_import_", "rd_income_import_")
    t = t.replace("home_rent_zip_", "rd_income_zip_")
    t = t.replace("home_rent_upload_", "rd_income_upload_")
    t = t.replace("TOOL_FROM_SCRATCH", "RD_DESKTOP_ROOT")
    t = t.replace("Tool From Scratch", "RD_Income_Limit_Tool")
    t = t.replace("home-rent-limit-web", "rd-income-limit-web")
    t = t.replace("HOME Rent Limit Package Generator", "RD Income Limit Package Generator")
    t = t.replace("HOME Rent Limit Web", "RD Income Limit Web")
    t = t.replace("HOME Rent API", "RD Income API")
    t = t.replace("HOME Rent Web", "RD Income Web")
    t = t.replace("home_rent_web_pids", "rd_income_web_pids")
    t = t.replace("ss_Insert_HOME_Rent_Limits_All.pkg", "ss_RD_Insert_Income_Limits.pkg")
    t = t.replace("HOME Rent Limit Tool", "RD Income Limit Tool")
    t = t.replace("HOME_RENT_TOOL_", "RD_INCOME_TOOL_")
    t = t.replace("HOME_RentLimits_Consolidated_2012-2026.xlsx", "RD_IncomeLimits_Consolidated_2020-2026.xlsx")
    if relpath.endswith("app.component.ts"):
        t = t.replace(
            "Import buildings, map Voyager filter, populate HOME rent limits, and export SQL packages.",
            "Import buildings, map Voyager RD filter, populate USDA RD income limits (2020–2026), and export SQL packages.",
        )
        t = t.replace("HOME Rent Limit sheet (2012–2026)", "RD income limit sheet (2020–2026)")
        t = t.replace(
            "Preview limits by HOME code before generating the Voyager package. Use the HOME Code dropdown when several metro areas apply.",
            "Preview limits by RD code before generating the Voyager package. Use the RD Code dropdown when several metro areas apply.",
        )
        t = t.replace("Populating rent limits…", "Populating income limits…")
        t = t.replace(
            "return c === 'year' || /^(fmr_|homerent|lowrent|highrent)/.test(c);",
            "return c === 'year' || /^climit\\d/i.test(c) || /^limit/i.test(c);",
        )
    if relpath.endswith("models.ts"):
        t = t.replace("DUPLICATE RENT LIMIT", "DUPLICATE INC LIMIT")
        t = t.replace("home_code: 'HOME Code'", "home_code: 'RD Code'")
    if relpath.endswith("desktop_messages.py"):
        t = t.replace("HOME codes updated.", "RD codes updated.")
        t = t.replace("HOME code(s)", "RD code(s)")
        t = t.replace("Rent master:", "Income master:")
        t = t.replace("Loaded rent data for", "Loaded income limit data for")
    if relpath.endswith("rent.py"):
        t = t.replace("HOME code not loaded", "RD code not loaded")
    if relpath.endswith("app.component.html"):
        t = t.replace("HOME codes", "RD codes")
        t = t.replace("HOME Code", "RD Code")
        t = t.replace("HOME code", "RD code")
        t = t.replace("HOME rent limits", "RD income limits")
        t = t.replace("2012–2026", "2020–2026")
        t = t.replace("rent rows", "limit rows")
        t = t.replace(
            "Maps Voyager filter values to HOME codes using the master sheet.",
            "Maps Voyager filter values to RD codes using the SharePoint RD Filter Sheet.",
        )
    if relpath.endswith("package.json"):
        t = t.replace('"name": "home-rent-limit-web"', '"name": "rd-income-limit-web"')
    return t


def main() -> None:
    if not HOME.is_dir():
        raise SystemExit(f"HOME reference not found: {HOME}")
    RD.mkdir(parents=True, exist_ok=True)
    assets = RD / "frontend" / "src" / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    gitkeep = assets / ".gitkeep"
    if not gitkeep.exists():
        gitkeep.write_text("", encoding="utf-8")

    for rel in COPY_REL:
        src = HOME / rel
        dst = RD / rel
        if not src.is_file():
            print(f"skip missing: {rel}")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix.lower() in TEXT_SUFFIX or rel.endswith(".example"):
            raw = src.read_text(encoding="utf-8")
            dst.write_text(transform(raw, rel.replace("\\", "/")), encoding="utf-8")
        else:
            shutil.copy2(src, dst)
        print(f"wrote {rel}")

    # Custom files (not copied verbatim)
    write_paths()
    write_workflow()
    write_main()
    write_manual()
    write_branding()
    write_index_html()
    write_env_example()
    write_run_api()
    write_setup()
    write_start()
    write_conftest()
    write_readme()
    print("scaffold complete")


def write_paths() -> None:
    (RD / "backend/app/paths.py").write_text(
        '''"""Add read-only RD desktop tool to sys.path (no changes to that project)."""

from __future__ import annotations

import sys
from pathlib import Path

_ANGULAR_ROOT = Path(__file__).resolve().parents[2]
RD_DESKTOP_ROOT = _ANGULAR_ROOT.parent / "RD_Income_Limit_Tool"


def ensure_tool_on_path() -> Path:
    root = RD_DESKTOP_ROOT.resolve()
    if not root.is_dir():
        raise RuntimeError(f"RD desktop tool not found: {root}")
    s = str(root)
    if s not in sys.path:
        sys.path.insert(0, s)
    return root
''',
        encoding="utf-8",
    )


def write_workflow() -> None:
    home_wf = (HOME / "backend/app/adapters/workflow.py").read_text(encoding="utf-8")
    t = home_wf.replace("home_rent_tool", "rd_income_tool")
    t = t.replace("MasterRentService", "MasterIncomeService")
    t = t.replace("HomeRentWorkflow", "RdIncomeWorkflow")
    t = t.replace('"""Mirrors main_window.py workflows — calls home_rent_tool only."""', '"""Mirrors main_window.py workflows — calls rd_income_tool only."""')
    t = t.replace("home_rent_import_", "rd_income_import_")
    t = t.replace("home_rent_zip_", "rd_income_zip_")
    t = t.replace('filename: str = "ss_Insert_HOME_Rent_Limits_All.pkg"', 'filename: str = ""')
    t = t.replace(
        'self.last_package_filename: str = "ss_Insert_HOME_Rent_Limits_All.pkg"',
        "self.last_package_filename: str = DEFAULT_PKG_NAME",
    )
    if "from rd_income_tool.config import DEFAULT_PKG_NAME" not in t:
        t = t.replace(
            "from rd_income_tool.package_sql import generate_package",
            "from rd_income_tool.config import DEFAULT_PKG_NAME\nfrom rd_income_tool.package_sql import generate_package",
        )
    t = t.replace(
        "        result = GeneratePackageResult(sql=sql, skipped=list(skip))\n        self.last_package_skipped = list(skip)\n        self.last_package_filename = result.filename\n        return result",
        "        result = GeneratePackageResult(sql=sql, skipped=list(skip), filename=DEFAULT_PKG_NAME)\n        self.last_package_skipped = list(skip)\n        self.last_package_filename = result.filename\n        return result",
    )
    (RD / "backend/app/adapters/workflow.py").write_text(t, encoding="utf-8")


def write_main() -> None:
    (RD / "backend/app/main.py").write_text(
        '''from app.paths import ensure_tool_on_path

ensure_tool_on_path()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import branding, buildings, county, help, package, rent, session, voyager

app = FastAPI(title="RD Income Limit Package Generator API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
''',
        encoding="utf-8",
    )


def write_manual() -> None:
    (RD / "backend/app/adapters/manual.py").write_text(
        '''"""User manual text for the web UI — aligned with rd_income_tool.user_manual (no CustomTkinter)."""

from __future__ import annotations

from rd_income_tool.config import APP_CREDIT, APP_TITLE

APP_SUBTITLE = (
    "Import buildings, map Voyager RD filter, populate USDA RD income limits, "
    "and export SQL packages."
)
TAB_BUILDING_MAPPING = "Building & Voyager Mapping"
TAB_INCOME_LIMITS_PACKAGE = "Income Limits & Package"

_WORKFLOW = """Buildings  →  Fetch HUD  →  Map Voyager  →  Income Limits tab  →  Populate  →  Generate Package

Do one step at a time. Check the table after each step before you continue."""


def _sections() -> list[tuple[str, str]]:
    return [
        (
            "Start here (first-time users)",
            f"This tool ({APP_TITLE}) imports compliance buildings, fills county and HUD fields, "
            "maps Voyager metro names from the SharePoint RD Filter Sheet, assigns RD income limit codes, "
            "loads 2020–2026 limits from the consolidated master, and exports a Voyager SQL package (.pkg).\\n\\n"
            "Master workbooks download from SharePoint (Shared Master File RD/) on first use. "
            "Sign in to Microsoft 365 on this PC.\\n\\n"
            "1. Building & Voyager Mapping — upload compliance Excel files or a .zip folder.\\n"
            "2. Fetch County / HUD.\\n"
            "3. Map Voyager (Filter).\\n"
            f"4. Open {TAB_INCOME_LIMITS_PACKAGE}.\\n"
            "5. Populate Template and preview an RD Code.\\n"
            "6. Generate Package to download the .pkg file.",
        ),
        (
            "Building table columns",
            "RD Code — Eight-character RD prefix code for income limits. "
            "Voyager HUD Area comes from Filter.xlsx. Other columns match compliance import fields.",
        ),
        (
            "Income Limits & Package tab",
            "Populate Template loads 2020–2026 RD income limits. "
            "Generate Package writes ss_RD_Insert_Income_Limits.pkg with wlinclimit / wlinclimitdet rows.",
        ),
        (
            "When something looks wrong",
            "DUPLICATE INC LIMIT — two buildings share the same RD Code; fix mapping before export.\\n"
            "NOT FOUND — fix county/city/County Town and Map Voyager again.",
        ),
    ]


def manual_payload() -> dict:
    return {
        "title": APP_TITLE,
        "subtitle": APP_SUBTITLE,
        "workflow": _WORKFLOW,
        "sections": [{"title": t, "body": b} for t, b in _sections()],
        "credit": APP_CREDIT,
    }
''',
        encoding="utf-8",
    )


def write_branding() -> None:
    (RD / "backend/app/api/routes/branding.py").write_text(
        '''from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.paths import RD_DESKTOP_ROOT

router = APIRouter(prefix="/branding", tags=["branding"])


@router.get("/yardi-logo-white")
def yardi_logo_white() -> FileResponse:
    for rel in (
        Path("assets") / "yardi_logo_white.png",
        Path("YArdilogo.png"),
        Path("rd_income_tool") / "yardi_logo_white.png",
    ):
        path = RD_DESKTOP_ROOT / rel
        if path.is_file():
            return FileResponse(path, media_type="image/png", filename="yardi_logo_white.png")
    raise HTTPException(status_code=404, detail="Yardi logo file not found next to RD desktop tool")
''',
        encoding="utf-8",
    )


def write_index_html() -> None:
    (RD / "frontend/src/index.html").write_text(
        """<!doctype html>
<html lang=\"en\">
  <head>
    <meta charset=\"utf-8\" />
    <title>RD Income Limit Package Generator</title>
    <base href=\"/\" />
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  </head>
  <body>
    <app-root></app-root>
  </body>
</html>
""",
        encoding="utf-8",
    )


def write_app_component_ts() -> None:
    src = (HOME / "frontend/src/app/app.component.ts").read_text(encoding="utf-8")
    t = transform(src, "frontend/src/app/app.component.ts")
    (RD / "frontend/src/app/app.component.ts").write_text(t, encoding="utf-8")


def write_env_example() -> None:
    (RD / ".env.example").write_text(
        """# Backend-only. Same names as desktop RD Income Limit Tool.

# RD_INCOME_TOOL_IMPLEMENTATION_ROOT=C:\\path\\to\\Implementation
# RD_INCOME_TOOL_FILTER_PATH=C:\\path\\to\\Filter Sheet..xlsx
# RD_INCOME_TOOL_INCOME_MASTER_PATH=C:\\path\\to\\RD_IncomeLimits_Consolidated_2020-2026.xlsx
# RD_INCOME_TOOL_HUD_MAPPING_PATH=C:\\path\\to\\Master_Sheet_Hud_Metro_Area_Names.xlsx
# RD_INCOME_TOOL_FORCE_SP_REFRESH=0
# RD_INCOME_TOOL_ALLOW_LOCAL_MASTERS=0
# RD_INCOME_TOOL_SSL_VERIFY=1
# RD_INCOME_TOOL_DISABLE_NOMINATIM=0
""",
        encoding="utf-8",
    )


def write_run_api() -> None:
    (RD / "run_api.bat").write_text(
        """@echo off
cd /d "%~dp0backend"
set PYTHONPATH=%CD%
python -m pip install -q -r "..\\RD_Income_Limit_Tool\\requirements.txt" -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
""",
        encoding="utf-8",
    )


def write_setup() -> None:
    (RD / "scripts/setup.bat").write_text(
        """@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0.."

echo ============================================
echo  RD Income Limit Web - Setup
echo ============================================
echo.

where python >nul 2>&1
if errorlevel 1 (
  echo ERROR: Python is not installed or not on PATH.
  exit /b 1
)

where node >nul 2>&1
if errorlevel 1 (
  echo ERROR: Node.js is not installed or not on PATH.
  exit /b 1
)

call "%~dp0ensure-node.bat"
if errorlevel 1 exit /b 1

if not exist "..\\RD_Income_Limit_Tool\\run_tool.py" (
  echo ERROR: RD desktop tool not found at ..\\RD_Income_Limit_Tool
  exit /b 1
)

if not exist "backend\\.venv" (
  python -m venv backend\\.venv
)

call backend\\.venv\\Scripts\\activate.bat
python -m pip install --upgrade pip
pip install -r backend\\requirements.txt
pip install -r ..\\RD_Income_Limit_Tool\\requirements.txt

cd frontend
call npm install
cd ..

call backend\\.venv\\Scripts\\activate.bat
python -m pytest -q tests\\test_api_smoke.py
echo Setup finished. Run scripts\\start.bat
exit /b 0
""",
        encoding="utf-8",
    )


def write_start() -> None:
    (RD / "scripts/start.bat").write_text(
        """@echo off
setlocal
cd /d "%~dp0.."

if not exist "backend\\.venv\\Scripts\\activate.bat" (
  echo Run scripts\\setup.bat first.
  pause
  exit /b 1
)

if not exist "frontend\\node_modules" (
  echo Run scripts\\setup.bat first.
  pause
  exit /b 1
)

echo Starting FastAPI backend on http://127.0.0.1:8000 ...
start "RD Income API" cmd /c "cd /d "%~dp0..\\backend" && call .venv\\Scripts\\activate.bat && python -m uvicorn app.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo Starting Angular frontend on http://localhost:4200 ...
start "RD Income Web" cmd /c "cd /d "%~dp0.." && call scripts\\npm-start.bat"

echo Open http://localhost:4200
pause
""",
        encoding="utf-8",
    )


def write_conftest() -> None:
    (RD / "tests/conftest.py").write_text(
        '''from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
TOOL = ROOT.parent / "RD_Income_Limit_Tool"

for p in (str(BACKEND), str(TOOL)):
    if p not in sys.path:
        sys.path.insert(0, p)
''',
        encoding="utf-8",
    )


def write_readme() -> None:
    (RD / "README.md").write_text(
        """# RD Income Limit Package Generator (Web)

Angular + FastAPI web UI for the **RD Income Limit Tool** desktop logic in `../RD_Income_Limit_Tool/`.

The HOME Rent Limit web app (`../angular-home-rent-tool/`) is **read-only reference** for UI patterns only.

## Quick start

1. `scripts\\setup.bat`
2. `scripts\\start.bat`
3. Open http://localhost:4200

Backend API: http://127.0.0.1:8000/docs

## Architecture

- **Frontend:** Angular 19 (`frontend/`) — Yardi-style layout matching the HOME web tool.
- **Backend:** FastAPI (`backend/`) — session workflow calling `rd_income_tool` modules unchanged.

Desktop Python project is on `sys.path` via `backend/app/paths.py`; it is not modified by this app.
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
