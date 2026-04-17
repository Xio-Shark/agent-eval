import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app, get_db
from database import Base
from models import User
from auth import get_password_hash

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(scope="function", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def create_user_and_token(username="alice", password="secret"):
    client.post("/auth/register", json={"username": username, "password": password})
    resp = client.post("/auth/login", json={"username": username, "password": password})
    return resp.json()["access_token"]


def test_register_and_login():
    r = client.post("/auth/register", json={"username": "alice", "password": "secret"})
    assert r.status_code == 201
    assert r.json()["username"] == "alice"

    r = client.post("/auth/login", json={"username": "alice", "password": "secret"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_duplicate_username():
    client.post("/auth/register", json={"username": "alice", "password": "secret"})
    r = client.post("/auth/register", json={"username": "alice", "password": "secret2"})
    assert r.status_code == 400


def test_create_and_list_todos():
    token = create_user_and_token()
    headers = {"Authorization": f"Bearer {token}"}

    r = client.post("/todos", json={"title": "Buy milk"}, headers=headers)
    assert r.status_code == 201
    todo_id = r.json()["id"]

    r = client.get("/todos", headers=headers)
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["title"] == "Buy milk"

    r = client.get(f"/todos/{todo_id}", headers=headers)
    assert r.status_code == 200
    assert r.json()["title"] == "Buy milk"


def test_update_and_delete_todo():
    token = create_user_and_token()
    headers = {"Authorization": f"Bearer {token}"}

    r = client.post("/todos", json={"title": "Old title"}, headers=headers)
    todo_id = r.json()["id"]

    r = client.put(f"/todos/{todo_id}", json={"title": "New title"}, headers=headers)
    assert r.status_code == 200
    assert r.json()["title"] == "New title"

    r = client.delete(f"/todos/{todo_id}", headers=headers)
    assert r.status_code == 204

    r = client.get(f"/todos/{todo_id}", headers=headers)
    assert r.status_code == 404


def test_unauthorized_access():
    r = client.get("/todos")
    assert r.status_code == 401


def test_empty_title_rejected():
    token = create_user_and_token()
    headers = {"Authorization": f"Bearer {token}"}
    r = client.post("/todos", json={"title": ""}, headers=headers)
    assert r.status_code == 422
