from fastapi import APIRouter, Depends, HTTPException

from app.adapters.desktop_messages import fetch_county_messages
from app.adapters.rows import rows_to_dicts
from app.adapters.workflow import RdIncomeWorkflow
from app.api.deps import get_workflow
from app.models.schemas import BuildingRowModel, FetchCountyResponse

router = APIRouter(prefix="/county", tags=["county"])


@router.post("/fetch", response_model=FetchCountyResponse)
def fetch_county_hud(wf: RdIncomeWorkflow = Depends(get_workflow)) -> FetchCountyResponse:
    if not wf.rows:
        raise HTTPException(status_code=400, detail="Import buildings first")
    try:
        result = wf.fetch_county_hud()
    except (PermissionError, FileNotFoundError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    info, warnings = fetch_county_messages(result, len(wf.rows), result.updated)
    return FetchCountyResponse(
        rows=[BuildingRowModel(**d) for d in rows_to_dicts(wf.rows)],
        updated=result.updated,
        unique_lookups=result.unique_lookups,
        town_filter_hits=result.town_filter_hits,
        missing_hud=result.missing_hud,
        filter_source=result.filter_source,
        info_messages=info,
        warning_messages=warnings,
    )
