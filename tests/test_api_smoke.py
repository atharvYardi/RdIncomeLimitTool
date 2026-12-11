from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_session_and_buildings_flow() -> None:
    r = client.post("/api/session")
    assert r.status_code == 200
    sid = r.json()["session_id"]
    headers = {"X-Session-Id": sid}

    r = client.get("/api/buildings", headers=headers)
    assert r.status_code == 200
    assert r.json()["rows"] == []

    r = client.post("/api/buildings/clear", headers=headers)
    assert r.status_code == 200