"""User manual text for the web UI — aligned with rd_income_tool.user_manual (no CustomTkinter)."""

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
            "loads 2020–2026 limits from the consolidated master, and exports a Voyager SQL package (.pkg).\n\n"
            "Master workbooks download from SharePoint (Shared Master File RD/) on first use. "
            "Sign in to Microsoft 365 on this PC.\n\n"
            "1. Building & Voyager Mapping — upload compliance Excel files or a .zip folder.\n"
            "2. Fetch County / HUD.\n"
            "3. Map Voyager (Filter).\n"
            f"4. Open {TAB_INCOME_LIMITS_PACKAGE}.\n"
            "5. Populate Template and preview an RD Code.\n"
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
            "DUPLICATE INC LIMIT — two buildings share the same RD Code; fix mapping before export.\n"
            "NOT FOUND — fix county/city/County Town and Map Voyager again.",
        ),
    ]


def manual_payload() -> dict:
    return {
        "title": APP_TITLE,
        "subtitle": APP_SUBTITLE,
        "tab_building": TAB_BUILDING_MAPPING,
        "tab_income": TAB_INCOME_LIMITS_PACKAGE,
        "workflow": _WORKFLOW,
        "sections": [{"heading": h, "body": b} for h, b in _sections()],
        "credit": APP_CREDIT,
    }
