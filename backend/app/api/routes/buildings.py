import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.adapters.desktop_messages import import_messages
from app.adapters.rows import rows_from_dicts, rows_to_dicts
from app.adapters.workflow import RdIncomeWorkflow
from app.api.deps import get_workflow
from app.models.schemas import (
    BuildingRowModel,
    BuildingsResponse,
    ImportResponse,
    ReplaceBuildingsRequest,
)

router = APIRouter(prefix="/buildings", tags=["buildings"])


@router.get("", response_model=BuildingsResponse)
def list_buildings(wf: RdIncomeWorkflow = Depends(get_workflow)) -> BuildingsResponse:
    return BuildingsResponse(rows=[BuildingRowModel(**d) for d in rows_to_dicts(wf.rows)])


@router.put("", response_model=BuildingsResponse)
def replace_buildings(
    body: ReplaceBuildingsRequest,
    wf: RdIncomeWorkflow = Depends(get_workflow),
) -> BuildingsResponse:
    wf.set_rows(rows_from_dicts([r.model_dump() for r in body.rows]))
    return BuildingsResponse(rows=[BuildingRowModel(**d) for d in rows_to_dicts(wf.rows)])


@router.post("/clear")
def clear_buildings(wf: RdIncomeWorkflow = Depends(get_workflow)) -> dict[str, bool]:
    wf.clear()
    return {"cleared": True}


@router.post("/import", response_model=ImportResponse)
async def import_buildings(
    files: list[UploadFile] = File(...),
    wf: RdIncomeWorkflow = Depends(get_workflow),
) -> ImportResponse:
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    tmp = Path(tempfile.mkdtemp(prefix="rd_income_upload_"))
    paths: list[Path] = []
    try:
        for uf in files:
            name = Path(uf.filename or "upload.xlsx").name
            if name.startswith("~$"):
                continue
            dest = tmp / name
            dest.write_bytes(await uf.read())
            paths.append(dest)
        if len(paths) == 1 and paths[0].suffix.lower() == ".zip":
            result = wf.import_uploaded_zip(paths[0])
        else:
            result = wf.import_uploaded_files(paths)
        info, warnings = import_messages(result, len(result.rows))
        return ImportResponse(
            rows=[BuildingRowModel(**d) for d in rows_to_dicts(result.rows)],
            files_processed=result.files_processed,
            file_row_counts=result.file_row_counts,
            skipped_dupes=result.skipped_dupes,
            errors=result.errors,
            info_messages=info,
            warning_messages=warnings,
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
