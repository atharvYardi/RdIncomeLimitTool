from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_manual_has_desktop_sections() -> None:
    r = client.get("/api/help/manual")
    assert r.status_code == 200
    data = r.json()
    assert "RD Income Limit Package Generator" in data["title"]
    assert data["sections"]
    assert any("Start here" in s["heading"] for s in data["sections"])


def test_main_imports_without_customtkinter() -> None:
    """Help route must not require desktop GUI packages."""
    import importlib

    import app.main as main_mod

    importlib.reload(main_mod)
    assert main_mod.app is not None
