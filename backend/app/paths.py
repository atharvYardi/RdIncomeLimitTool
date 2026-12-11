"""Add read-only RD desktop tool to sys.path (no changes to that project)."""

from __future__ import annotations

import sys
from pathlib import Path

_ANGULAR_ROOT = Path(__file__).resolve().parents[2]
RD_DESKTOP_ROOT = _ANGULAR_ROOT.parent / "RD_Income_Limit_Tool"


def ensure_tool_on_path() -> Path:
    root = RD_DESKTOP_ROOT.resolve()
    if not root.is_dir():
        raise RuntimeError(f"RD desktop tool not found: {root}")
    s = str(root)
    if s not in sys.path:
        sys.path.insert(0, s)
    return root
