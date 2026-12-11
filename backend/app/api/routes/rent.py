from fastapi import APIRouter, Depends, HTTPException

from app.adapters.desktop_messages import populate_messages
from app.adapters.rows import dataframe_to_records
from app.adapters.workflow import RdIncomeWorkflow
from app.api.deps import get_workflow
from app.models.schemas import PopulateResponse, RentPreviewResponse

router = APIRouter(prefix="/rent", tags=["rent"])
HIDE = frozenset({"State Code", "State Name"})


@router.post("/populate", response_model=PopulateResponse)
def populate_rent(wf: RdIncomeWorkflow = Depends(get_workflow)) -> PopulateResponse:
    if not wf.rows:
        raise HTTPException(status_code=400, detail="No building rows")
    try:
        result = wf.populate_rent()
    except (PermissionError, FileNotFoundError, OSError, RuntimeError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    codes = wf.rent_codes()
    info, warnings = populate_messages(result, len(codes))
    return PopulateResponse(
        home_codes=codes,
        skipped=result.skipped,
        map_issues=result.map_issues,
        rent_master_source=result.rent_master_source,
        info_messages=info,
        warning_messages=warnings,
    )


@router.get("/codes")
def rent_codes(wf: RdIncomeWorkflow = Depends(get_workflow)) -> dict[str, list[str]]:
    return {"home_codes": wf.rent_codes()}


@router.get("/preview/{code}", response_model=RentPreviewResponse)
def rent_preview(code: str, wf: RdIncomeWorkflow = Depends(get_workflow)) -> RentPreviewResponse:
    df = wf.rent_preview(code)
    if df is None or df.empty:
        raise HTTPException(status_code=404, detail="RD code not loaded")
    cols = [str(c) for c in df.columns if str(c) not in HIDE]
    return RentPreviewResponse(
        code=code, columns=cols, rows=dataframe_to_records(df[cols])
    )
