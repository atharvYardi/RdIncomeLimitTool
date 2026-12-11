import sys
from pathlib import Path

# Allow `from app.main import app` when pytest is run from the repo root or backend/.
_ROOT = Path(__file__).resolve().parents[1]
_BACKEND = _ROOT / "backend"
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))