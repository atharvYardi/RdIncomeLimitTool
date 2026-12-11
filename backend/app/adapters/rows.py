from __future__ import annotations

from typing import Any

import pandas as pd

from rd_income_tool.home_codes import BuildingRow


def row_to_dict(row: BuildingRow) -> dict[str, str]:
    return {
        "address": row.address or "",
        "city": row.city or "",
        "state": row.state or "",
        "zip": row.zip or "",
        "county": row.county or "",
        "county_town": row.county_town or "",
        "building_id": row.building_id or "",
        "hud_area": row.hud_area or "",
        "voyager_hud": row.voyager_hud or "",
        "home_code": row.home_code or "",
    }


def row_from_dict(data: dict[str, Any]) -> BuildingRow:
    return BuildingRow(
        address=str(data.get("address") or ""),
        city=str(data.get("city") or ""),
        state=str(data.get("state") or ""),
        zip=str(data.get("zip") or ""),
        county=str(data.get("county") or ""),
        county_town=str(data.get("county_town") or ""),
        building_id=str(data.get("building_id") or ""),
        hud_area=str(data.get("hud_area") or ""),
        voyager_hud=str(data.get("voyager_hud") or ""),
        home_code=str(data.get("home_code") or ""),
    )


def rows_from_dicts(items: list[dict[str, Any]]) -> list[BuildingRow]:
    return [row_from_dict(x) for x in items]


def rows_to_dicts(rows: list[BuildingRow]) -> list[dict[str, str]]:
    return [row_to_dict(r) for r in rows]


def dataframe_to_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    if df is None or df.empty:
        return []
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            out[col] = out[col].dt.strftime("%Y-%m-%d")
    out = out.where(pd.notna(out), None)
    return out.to_dict(orient="records")
