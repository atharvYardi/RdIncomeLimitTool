from __future__ import annotations

import uuid
from threading import Lock

from app.adapters.workflow import RdIncomeWorkflow


class SessionStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self._sessions: dict[str, RdIncomeWorkflow] = {}

    def create(self) -> str:
        sid = str(uuid.uuid4())
        with self._lock:
            self._sessions[sid] = RdIncomeWorkflow()
        return sid

    def get(self, session_id: str) -> RdIncomeWorkflow | None:
        with self._lock:
            return self._sessions.get(session_id)

    def delete(self, session_id: str) -> bool:
        with self._lock:
            return self._sessions.pop(session_id, None) is not None


session_store = SessionStore()
