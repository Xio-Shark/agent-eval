from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base, get_db
from main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_todo.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def setup_module(module):
    Base.metadata.create_all(bind=engine)


def teardown_module(module):
    Base.metadata.drop_all(bind=engine)


def test_register_and_login_and_todo_crud():
    # Register
    response = client.post("/register", json={"username": "testuser", "password": "testpass"})
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "testuser"

    # Duplicate register
    response = client.post("/register", json={"username": "testuser", "password": "testpass"})
    assert response.status_code == 400

    # Login
    response = client.post("/login", data={"username": "testuser", "password": "testpass"})
    assert response.status_code == 200
    token = response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create todo
    response = client.post("/todos", json={"title": "Buy milk"}, headers=headers)
    assert response.status_code == 200
    todo = response.json()
    assert todo["title"] == "Buy milk"
    todo_id = todo["id"]

    # List todos
    response = client.get("/todos", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) == 1

    # Get todo
    response = client.get(f"/todos/{todo_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Buy milk"

    # Update todo
    response = client.put(f"/todos/{todo_id}", json={"completed": True}, headers=headers)
    assert response.status_code == 200
    assert response.json()["completed"] is True

    # Delete todo
    response = client.delete(f"/todos/{todo_id}", headers=headers)
    assert response.status_code == 204

    # Delete non-existent todo
    response = client.delete(f"/todos/{todo_id}", headers=headers)
    assert response.status_code == 404

    # Access without token
    response = client.get("/todos")
    assert response.status_code == 401
