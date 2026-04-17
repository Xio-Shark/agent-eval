# Todo API

基于 FastAPI + SQLAlchemy + SQLite 的 Todo REST API，支持用户注册、JWT 登录与 Todo CRUD。

## 快速开始

1. 安装依赖
   ```bash
   pip install -r requirements.txt
   ```

2. 启动服务
   ```bash
   uvicorn main:app --reload
   ```

3. 访问 API 文档
   - Swagger UI: http://127.0.0.1:8000/docs
   - ReDoc: http://127.0.0.1:8000/redoc

## 运行测试

```bash
pytest -v
```

## 配置

复制 `.env.example` 为 `.env` 并根据需要修改：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | SQLite 数据库地址 | `sqlite:///./todos.db` |
| `SECRET_KEY` | JWT 签名密钥 | `change-me-in-production` |
| `ALGORITHM` | JWT 算法 | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token 有效期（分钟） | `30` |
