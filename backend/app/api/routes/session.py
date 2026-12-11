from fastapi import APIRouter, Header

from app.api.deps import SESSION_HEADER
from app.models.schemas import SessionCreated
from app.services.session_store import session_store

router = APIRouter(prefix="/session", tags=["session"])


@router.post("", response_model=SessionCreated)
def create_session() -> SessionCreated:
    return SessionCreated(session_id=session_store.create())


@router.delete("")
def delete_session(x_session_id: str = Header(alias=SESSION_HEADER)) -> dict[str, bool]:
    return {"deleted": session_store.delete(x_session_id)}
