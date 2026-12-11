from fastapi import APIRouter

from app.adapters.manual import manual_payload

router = APIRouter(prefix="/help", tags=["help"])


@router.get("/manual")
def user_manual() -> dict:
    return manual_payload()
