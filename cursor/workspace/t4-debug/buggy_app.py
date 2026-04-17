from fastapi import FastAPI, HTTPException, status

app = FastAPI()

database: dict[int, dict] = {}


@app.get("/users/{user_id}")
def get_user(user_id: int):
    if user_id not in database:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return database[user_id]


def _next_user_id() -> int:
    return max(database.keys(), default=0) + 1


@app.post("/users")
def create_user(name: str, age: int):
    user_id = _next_user_id()
    database[user_id] = {"name": name, "age": age}
    return {"id": user_id}
