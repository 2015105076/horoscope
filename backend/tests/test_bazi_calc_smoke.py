from fastapi.testclient import TestClient

from app.main import app


def test_bazi_calc_smoke():
    client = TestClient(app)
    payload = {
        "birth_datetime": "1998-06-12T14:30",
        "timezone": "Asia/Shanghai",
        "gender": "male",
        "topic": "career",
    }
    res = client.post("/api/bazi/calc", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data.get("ok") is True
    assert "bazi" in data and "skeleton" in data
