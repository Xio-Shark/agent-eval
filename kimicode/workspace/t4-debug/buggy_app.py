from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

database = {}


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1)
    age: int = Field(..., ge=0)


class UserOut(BaseModel):
    id: int
    name: str
    age: int


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int):
    user = database.get(user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return {"id": user_id, **user}


@app.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate):
    user_id = max(database.keys(), default=0) + 1
    database[user_id] = {"name": user.name, "age": user.age}
    return {"id": user_id, **database[user_id]}
