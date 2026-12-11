from fastapi import Header, HTTPException

from app.adapters.workflow import RdIncomeWorkflow
from app.services.session_store import session_store

SESSION_HEADER = "X-Session-Id"


def get_workflow(
    x_session_id: str | None = Header(default=None, alias=SESSION_HEADER),
) -> RdIncomeWorkflow:
    if not x_session_id:
        raise HTTPException(status_code=401, detail="Missing X-Session-Id header")
    wf = session_store.get(x_session_id)
    if wf is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return wf
