import os

# 确保在导入 main 前使用内存库（与 conftest 一致）
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from fastapi.testclient import TestClient

from database import Base, engine
from main import app


def setup_module():
    Base.metadata.create_all(bind=engine)


def teardown_module():
    Base.metadata.drop_all(bind=engine)


def test_register_login_and_todo_crud():
    with TestClient(app) as client:
        r = client.post(
            "/auth/register",
            json={"username": "alice", "password": "secret123"},
        )
        assert r.status_code == 201
        assert r.json()["username"] == "alice"

        r2 = client.post(
            "/auth/register",
            json={"username": "alice", "password": "x"},
        )
        assert r2.status_code == 409

        token = client.post(
            "/auth/login",
            data={"username": "alice", "password": "secret123"},
        ).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        r3 = client.post(
            "/todos",
            json={"title": "Buy milk", "description": "1L"},
            headers=headers,
        )
        assert r3.status_code == 201
        tid = r3.json()["id"]

        r4 = client.get("/todos", headers=headers)
        assert r4.status_code == 200
        assert len(r4.json()) == 1

        r5 = client.get(f"/todos/{tid}", headers=headers)
        assert r5.json()["title"] == "Buy milk"

        r6 = client.patch(
            f"/todos/{tid}",
            json={"title": "Buy oat milk"},
            headers=headers,
        )
        assert r6.json()["title"] == "Buy oat milk"

        r7 = client.delete(f"/todos/{tid}", headers=headers)
        assert r7.status_code == 204

        r8 = client.get(f"/todos/{tid}", headers=headers)
        assert r8.status_code == 404
