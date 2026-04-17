from fastapi import FastAPI, HTTPException

app = FastAPI()

database = {}

@app.get("/users/{user_id}")
def get_user(user_id: int):
    user = database.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.post("/users")
def create_user(name: str, age: int):
    user_id = len(database) + 1
    database[user_id] = {"id": user_id, "name": name, "age": age}
    return {"id": user_id}
