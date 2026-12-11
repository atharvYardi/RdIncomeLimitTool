from fastapi import APIRouter, Depends, HTTPException

from app.adapters.desktop_messages import map_voyager_messages
from app.adapters.rows import rows_to_dicts
from app.adapters.workflow import RdIncomeWorkflow
from app.api.deps import get_workflow
from app.models.schemas import BuildingRowModel, MapVoyagerResponse

router = APIRouter(prefix="/voyager", tags=["voyager"])


@router.post("/map", response_model=MapVoyagerResponse)
def map_voyager(wf: RdIncomeWorkflow = Depends(get_workflow)) -> MapVoyagerResponse:
    if not wf.rows:
        raise HTTPException(status_code=400, detail="No building rows")
    try:
        result = wf.map_voyager()
    except (PermissionError, FileNotFoundError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    info, warnings = map_voyager_messages(result.issues)
    return MapVoyagerResponse(
        rows=[BuildingRowModel(**d) for d in rows_to_dicts(wf.rows)],
        issues=result.issues,
        info_messages=info,
        warning_messages=warnings,
    )
