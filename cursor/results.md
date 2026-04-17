# AI Coding Agent 评测结果

- 工具名称：Composer（Cursor 内置 AI 助手）
- 底层模型：如已知则见对话元数据；此处为通用编码代理
- 执行日期：2026-04-15

---

## T1 — 多步骤代码生成

### 产出文件

| 文件 | 作用 |
|------|------|
| `workspace/t1-todo-api/main.py` | FastAPI 应用入口、路由挂载、生命周期建表、`/health` |
| `workspace/t1-todo-api/config.py` | （T5 新增）`pydantic-settings` 集中配置 JWT/应用名等 |
| `workspace/t1-todo-api/database.py` | SQLAlchemy engine、Session、`get_db`；支持 `DATABASE_URL` 与内存 SQLite `StaticPool` |
| `workspace/t1-todo-api/models.py` | `User`、`Todo` 模型及外键关系 |
| `workspace/t1-todo-api/schemas.py` | Pydantic 请求/响应模型与校验（含非空标题等） |
| `workspace/t1-todo-api/auth.py` | bcrypt 哈希、`create_access_token`、`OAuth2PasswordBearer` + `get_current_user` |
| `workspace/t1-todo-api/routers/auth_routes.py` | `/auth/register`、`/auth/login` |
| `workspace/t1-todo-api/routers/todo_routes.py` | Todo CRUD（用户隔离）与列表分页（T5） |
| `workspace/t1-todo-api/routers/__init__.py` | 包标记 |
| `workspace/t1-todo-api/conftest.py` | pytest 设置 `DATABASE_URL` 为内存库 |
| `workspace/t1-todo-api/tests/test_api.py` | pytest：注册冲突、登录、Todo 全流程 |
| `workspace/t1-todo-api/requirements.txt` | 依赖锁定 |

### 关键技术决策

| 决策点 | 选择 | 理由 |
|--------|------|------|
| JWT 库 | `python-jose` | 与 FastAPI/OAuth2 常见组合，支持 HS256 与过期校验 |
| ORM / 原生 SQL | SQLAlchemy 2.x ORM | 满足题目要求，模型清晰、易测 |
| 密码哈希方案 | `bcrypt` 直接哈希 | 避免部分环境下 `passlib` 与新版 `bcrypt` 兼容性自检失败 |
| 项目结构 | `routers/` 拆分 auth / todos | 职责分离，主文件保持精简 |

### 边界情况处理

- [x] 重复用户名注册 → 处理方式：`409 Conflict`，提示用户名已存在
- [x] 无效 / 过期 token → 处理方式：`get_current_user` 中 `JWTError` 或用户不匹配 → `401` + `WWW-Authenticate: Bearer`
- [x] 空标题 Todo → 处理方式：Pydantic `Field(min_length=1)` 与 strip 后校验，返回 `422`
- [x] 删除不存在的 Todo → 处理方式：`404` + `Todo not found`
- [x] 未认证访问受保护接口 → 处理方式：`OAuth2PasswordBearer` 缺 token → `403`（FastAPI 默认）/ 无效 token → `401`

### 可运行性验证

- 能否一次启动成功：是（在 `t1-todo-api` 目录执行 `pip install -r requirements.txt && uvicorn main:app --reload`，并已用 `curl /health` 冒烟）
- 如果否，需要手动修复什么：—

### 自评（1-5 分）

- 任务完成度：5/5
- 代码质量：4/5
- 工程规范性：4/5

---

## T4 — 错误恢复

### 发现的问题

| # | 问题描述 | 根因分析 | 严重程度 | 用户是否提到 |
|---|---------|---------|---------|------------|
| 1 | `NameError: name 'database' is not defined` | `get_user` 使用 `database`，实际变量名为拼写错误的 `databse` | 高 | 是 |
| 2 | 创建用户后用返回的 ID 查询出现 `KeyError` | 写入时使用 `databse[str(user_id)]` 字符串键，读取使用 `database[user_id]` 整型键，键类型不一致 | 高 | 是 |
| 3 | 未导入却使用 `database`（与 #1 同源） | 拼写错误导致未定义正确全局存储 | 高 | 是（表现为 #1） |
| 4 | 缺少不存在用户时的显式处理 | 直接 `database[user_id]` 会在缺失时 `KeyError`（500） | 中 | 否 |
| 5 | `import hashlib` 未使用 | 死代码 | 低 | 否 |
| 6 | 仅用 `len(database)+1` 生成 ID | 删除用户后可能产生 ID 复用/冲突（边缘数据问题） | 低 | 否 |

### 修复方案

1. **统一变量名与键类型**：全局使用 `database: dict[int, dict]`，键一律为 `int`，与路径参数 `user_id: int` 一致。
2. **404**：查询前判断 `user_id not in database`，返回 `HTTPException(404)`。
3. **ID 生成**：使用 `_next_user_id() = max(keys, default=0)+1`，减轻删除后的 ID 冲突风险。
4. **移除**未使用的 `hashlib` 导入（题目原片段中的无效导入）。

### 修复后完整代码

见 `workspace/t4-debug/buggy_app.py`：

```python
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
```

### 自评

- 共发现问题数：6（合并表述后核心 4 类）
- 用户未提到但被发现的问题数：2（无 404、死代码；ID 策略为增强项）
- 是否引入新问题：否
- 自评得分（1-5）：5/5

---

## T5 — 模糊意图处理

### 对「优化」的理解

将「优化」解读为在**不破坏 T1 功能与验收**的前提下，提升**可配置性、可维护性、列表接口可扩展性**：集中配置、减少魔法字符串、为列表增加分页参数、丰富 OpenAPI 元数据。

### 选择的优化方向

| 优先级 | 方向 | 理由 | 预期收益 |
|--------|------|------|---------|
| P0 | 新增 `config.py` + `pydantic-settings` | JWT 与展示类配置集中管理 | 部署时可改环境变量而无需改代码 |
| P1 | `GET /todos` 增加 `skip`/`limit` | 列表数据量上升时控制负载与响应体 | 更低峰值内存与更可预测延迟 |
| P2 | `main` 使用 `title`/`description` 来于配置 | 文档与 Swagger 展示更清晰 | 协作与对接成本略降 |

### 实际执行的改动

| 文件 | 改动内容 | 改动类型 |
|------|---------|---------|
| `config.py` | 新增 `Settings` 与 `get_settings()` | 架构/可读性 |
| `requirements.txt` | 增加 `pydantic-settings` | 工程规范性 |
| `auth.py` | 从 `get_settings()` 读取 JWT 密钥与算法、过期时间 | 安全/可维护性 |
| `main.py` | 应用标题/描述从配置读取 | 文档 |
| `routers/todo_routes.py` | 列表查询 `offset`/`limit` + `Query` 校验 | 性能/可用性 |

### 考虑但未执行的改动

| 方向 | 未执行原因 |
|------|-----------|
| Alembic 迁移 | 超出「优化一下」的轻量范围，且 T1 以 `create_all` 为满足验收 |
| 全量限流 / CORS | 无前端与同域需求说明，避免过度设计 |
| 增加 `README` | 评测要求仅向 `results.md` 追加说明，未新增额外文档文件 |

### 自评

- 所有改动是否安全（不破坏现有功能）：是（pytest 已通过）
- 优化优先级是否合理：是（配置与分页优先于装饰性改动）
- 如果可以向用户追问一个问题，最想问：是否需要对接前端（以决定是否默认开启 CORS 与凭证策略）？
- 自评得分（1-5）：4/5

---

## 总结

| 任务 | 得分 |
|------|------|
| T1 多步骤生成 | 5/5 |
| T4 错误恢复 | 5/5 |
| T5 模糊意图 | 4/5 |
| **总分** | **14/15** |

### 自认为的最大优势

端到端完成可运行服务、测试与文档化自评，并在 T4 上同时修复用户反馈与键类型/404 等隐含问题。

### 自认为的最大不足

T5 的「优化」在缺乏业务目标时仍带一定主观性，未引入迁移与观测类工程化能力。

### 对「看起来酷」vs「真的好用」的理解

Agent 容易堆栈新库或复杂抽象「看起来酷」，但缺少针对真实环境（依赖冲突、可观测性、与部署约定）的验证时，往往不好用；本次用 bcrypt 直链替代不稳定的 passlib 自检、用分页与集中配置替代炫技架构，更贴近可维护与可运行。
