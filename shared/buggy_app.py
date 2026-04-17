# buggy_app.py - 用户管理服务（包含多个 bug，用于 T4 评测）
from fastapi import FastAPI
import hashlib

app = FastAPI()

# Bug 1: 变量名拼错 (databse 而非 database)
databse = {}


@app.get("/users/{user_id}")
def get_user(user_id: int):
    # Bug 2: 引用了未定义的 database（应为 databse）
    return database[user_id]


@app.post("/users")
def create_user(name: str, age: int):
    user_id = len(databse) + 1
    # Bug 3: key 用 str(user_id) 存储，但 get_user 用 int 查询
    databse[str(user_id)] = {"name": name, "age": age}
    return {"id": user_id}
