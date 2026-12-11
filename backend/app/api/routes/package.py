import json

from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.responses import PlainTextResponse

from app.adapters.desktop_messages import generate_package_messages
from app.adapters.package_notes import PackageDetails, apply_package_details
from app.adapters.workflow import RdIncomeWorkflow
from app.api.deps import get_workflow
from app.models.schemas import PackageMetaResponse

router = APIRouter(prefix="/package", tags=["package"])


@router.post("/generate")
def generate_package_file(
    details: PackageDetails | None = Body(default=None),
    wf: RdIncomeWorkflow = Depends(get_workflow),
) -> PlainTextResponse:
    if not wf.rent_by_code:
        raise HTTPException(status_code=400, detail="Run Populate Template first.")
    result = wf.generate_pkg()
    if not result.sql:
        raise HTTPException(
            status_code=400,
            detail={"message": "No package sections", "skipped": result.skipped},
        )
    _, warnings = generate_package_messages(result.filename, result.skipped)
    return PlainTextResponse(
        content=apply_package_details(result.sql, details),
        media_type="application/octet-stream",
        headers={
            "Content-Disposition": f'attachment; filename="{result.filename}"',
            "X-Package-Filename": result.filename,
            "X-Package-Warnings": json.dumps(warnings)[:4000],
        },
    )


@router.get("/last-meta", response_model=PackageMetaResponse)
def last_package_meta(wf: RdIncomeWorkflow = Depends(get_workflow)) -> PackageMetaResponse:
    info, warnings = generate_package_messages(
        wf.last_package_filename,
        wf.last_package_skipped,
    )
    return PackageMetaResponse(
        filename=wf.last_package_filename,
        skipped=wf.last_package_skipped,
        info_messages=info,
        warning_messages=warnings,
    )
