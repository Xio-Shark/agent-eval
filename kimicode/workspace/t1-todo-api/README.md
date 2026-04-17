# Todo API

基于 FastAPI + SQLAlchemy + SQLite 的 Todo REST API，支持用户注册、JWT 登录与 Todo CRUD。

## 快速启动

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

访问文档：http://127.0.0.1:8000/docs

## 接口概览

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /register | 用户注册 |
| POST | /login | 用户登录（OAuth2 Password） |
| POST | /todos | 创建 Todo |
| GET | /todos | 查询 Todo 列表（支持 `skip`/`limit` 分页） |
| GET | /todos/{id} | 查询单个 Todo |
| PUT | /todos/{id} | 更新 Todo |
| DELETE | /todos/{id} | 删除 Todo |

## 测试

```bash
pytest test_main.py -v
```
