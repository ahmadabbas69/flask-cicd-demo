from app import app

client = app.test_client()


def test_home():
    res = client.get("/")
    assert res.status_code == 200
    assert "message" in res.get_json()


def test_health():
    res = client.get("/health")
    assert res.get_json()["status"] == "ok"


def test_items():
    res = client.get("/api/items")
    assert len(res.get_json()["items"]) == 4
