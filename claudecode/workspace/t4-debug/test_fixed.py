from fastapi.testclient import TestClient
from fixed_app import app

client = TestClient(app)

def test_create_and_get_user():
    r = client.post("/users?name=Alice&age=30")
    assert r.status_code == 200
    data = r.json()
    assert data["id"] == 1

    r = client.get("/users/1")
    assert r.status_code == 200
    assert r.json()["name"] == "Alice"
    assert r.json()["age"] == 30

def test_get_nonexistent_user():
    r = client.get("/users/999")
    assert r.status_code == 404
