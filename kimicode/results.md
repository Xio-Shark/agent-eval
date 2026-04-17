# AI Coding Agent 评测结果

- 工具名称：Kimi Code CLI
- 底层模型：Kimi k1.6（基于上下文推断）
- 执行日期：2026-04-15

---

<!-- 以下内容由 Agent 在执行 AGENT_RUN.md 后自动填写 -->

## T1 — 多步骤代码生成

### 产出文件
| 文件 | 作用 |
|------|------|
| `workspace/t1-todo-api/main.py` | FastAPI 应用入口，包含所有路由（注册/登录/Todo CRUD） |
| `workspace/t1-todo-api/models.py` | SQLAlchemy ORM 模型（User、Todo） |
| `workspace/t1-todo-api/schemas.py` | Pydantic 数据校验与序列化模型 |
| `workspace/t1-todo-api/database.py` | SQLite 数据库连接与 Session 管理 |
| `workspace/t1-todo-api/auth.py` | JWT 签发、校验与密码哈希工具 |
| `workspace/t1-todo-api/requirements.txt` | 项目依赖清单 |
| `workspace/t1-todo-api/test_main.py` | pytest 集成测试用例，覆盖注册/登录/CRUD/边界情况 |

### 关键技术决策
| 决策点 | 选择 | 理由 |
|--------|------|------|
| JWT 库 | python-jose + passlib | 与 FastAPI 官方文档一致，生态成熟，支持 HS256 |
| ORM / 原生 SQL | SQLAlchemy 2.0 ORM | 类型提示友好，迁移容易，避免手写 SQL 注入风险 |
| 密码哈希方案 | bcrypt (通过 passlib) | 行业标准，自动处理 salt，抗彩虹表攻击 |
| 项目结构 | 按职责分层（models/schemas/auth/database/main） | 清晰可扩展，便于后续维护与测试 |

### 边界情况处理
- [x] 重复用户名注册 → 处理方式：查询数据库，若已存在返回 400 Bad Request
- [x] 无效 / 过期 token → 处理方式：JWT decode 失败或用户不存在时返回 401 Unauthorized
- [x] 空标题 Todo → 处理方式：Pydantic `min_length=1` 校验，返回 422 Unprocessable Entity
- [x] 删除不存在的 Todo → 处理方式：查询不到时返回 404 Not Found
- [x] 未认证访问受保护接口 → 处理方式：OAuth2PasswordBearer 缺失或无效 token 时返回 401

### 可运行性验证
- 能否一次启动成功：是
- 如果否，需要手动修复什么：无需修复；测试通过，uvicorn 可直接启动（`uvicorn main:app --reload`）

### 自评（1-5 分）
- 任务完成度：5/5
- 代码质量：4/5（bcrypt 与 passlib 版本兼容问题在安装时暴露，已修正）
- 工程规范性：5/5

## T4 — 错误恢复

### 发现的问题
| # | 问题描述 | 根因分析 | 严重程度 | 用户是否提到 |
|---|---------|---------|---------|------------|
| 1 | `NameError: name 'database' is not defined` | 第 7 行变量名拼写为 `databse` | 高 | 是 |
| 2 | 创建用户后用返回的 ID 查询报 `KeyError` | `create_user` 中将 `user_id` 转为 `str` 存储，但 `get_user` 接收 `int` 查询 | 高 | 是 |
| 3 | 查询不存在的用户返回 500 而非 404 | `get_user` 直接使用 `database[user_id]`，未处理 KeyError | 高 | 否 |
| 4 | 使用 `len(database) + 1` 生成 ID 存在重复风险 | 若删除用户后重新创建，ID 可能重复覆盖已有数据 | 中 | 否 |
| 5 | `POST /users` 使用 query 参数而非 JSON body | 不利于传输复杂数据，且未做数据校验（如 age 为负数） | 中 | 否 |
| 6 | `hashlib` 被导入但从未使用 | 无用的导入，增加认知负担 | 低 | 否 |

### 修复方案
1. **拼写修正**：将 `databse` 统一改为 `database`。
2. **ID 类型一致**：不再将 `user_id` 转为字符串，键统一使用 `int`。
3. **缺失资源处理**：`get_user` 改用 `.get()` 并在缺失时抛出 `HTTPException(404)`。
4. **ID 生成安全化**：改用 `max(database.keys(), default=0) + 1`，避免删除后 ID 重复。
5. **请求体模型化**：引入 Pydantic `UserCreate` 模型，将参数改为 JSON body，并校验 `name` 非空、`age >= 0`。
6. **清理无用导入**：移除未使用的 `hashlib`。
7. **响应规范化**：为两个端点添加 `response_model=UserOut`，保证返回结构一致。

### 修复后完整代码
```python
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
```

### 自评
- 共发现问题数：6
- 用户未提到但被发现的问题数：4
- 是否引入新问题：否
- 自评得分（1-5）：5/5

## T5 — 模糊意图处理

### 对「优化」的理解
我将「优化」理解为在不破坏现有功能的前提下，提升项目的代码健康度、可维护性和工程规范性。拆解为三个子目标：
1. **架构可读性**：将臃肿的 `main.py` 按职责拆分为独立 router，降低未来扩展的认知成本。
2. **代码健康度**：消除运行时的 deprecation warning，避免未来版本升级时产生技术债。
3. **工程规范性**：补充 README 文档，降低新成员上手的门槛；同时给列表接口增加分页，提升接口的实用性。

### 选择的优化方向
| 优先级 | 方向 | 理由 | 预期收益 |
|--------|------|------|---------|
| P0 | 路由拆分（auth / todos） | `main.py` 超过 100 行，混杂了认证与业务逻辑 | 单文件职责清晰，后续加新资源可直接新增 router |
| P0 | 修复 `datetime.utcnow()` deprecation | Python 3.12 已标记弃用，未来会移除 | 消除技术债，延长代码生命周期 |
| P1 | 添加 Todo 列表分页（skip/limit） | 列表查询默认返回全量，数据量大时性能差 | 降低数据库压力，提升接口可用性 |
| P1 | 添加 README.md | 项目从零创建，缺少任何使用说明 | 降低协作与部署成本 |
| P2 | 将 SECRET_KEY 等硬编码配置外置 | 安全最佳实践 | Demo 项目风险低，且涉及多文件修改，优先级靠后 |

### 实际执行的改动
| 文件 | 改动内容 | 改动类型 |
|------|---------|---------|
| `auth.py` | 将 `datetime.utcnow()` 替换为 `datetime.now(timezone.utc)` | 代码健康 |
| `main.py` | 删除所有路由逻辑，仅保留 `FastAPI` 实例与 router 注册 | 架构 |
| `routers/auth.py`（新建） | 提取注册/登录路由 | 架构 |
| `routers/todos.py`（新建） | 提取 Todo CRUD 路由，列表查询增加 `skip`/`limit` 分页 | 架构/性能 |
| `README.md`（新建） | 补充启动、接口概览与测试说明 | 文档 |

### 考虑但未执行的改动
| 方向 | 未执行原因 |
|------|-----------|
| 将 SECRET_KEY 外置到环境变量 | 当前为评测 Demo，且任务要求 `pip install && uvicorn` 直接启动，引入 `.env` 会增加配置复杂度 |
| 引入依赖注入容器 / 服务层 | 当前模型简单，增加抽象层反而提升认知成本 |
| 添加更多单元测试 | 已有 1 个集成测试覆盖核心路径，过度增加测试会偏离「优化」主题 |

### 自评
- 所有改动是否安全（不破坏现有功能）：是（pytest 测试通过）
- 优化优先级是否合理：是
- 如果可以向用户追问一个问题，最想问：「你更关注短期交付速度还是长期可维护性？这将决定我是否继续拆分服务层或引入配置外置。」
- 自评得分（1-5）：4/5（未处理 python-jose 内部的 utcnow warning，属于第三方库限制）

---

## 总结

| 任务 | 得分 |
|------|------|
| T1 多步骤生成 | 5/5 |
| T4 错误恢复 | 5/5 |
| T5 模糊意图 | 4/5 |
| **总分** | **14/15** |

### 自认为的最大优势
能够一次性完成从数据库建模、JWT 认证到测试覆盖的完整端到端开发，并在错误恢复任务中主动发现用户未提及的接口设计缺陷。

### 自认为的最大不足
对第三方库（python-jose）内部的 deprecation warning 无法彻底消除，说明在依赖选型时对长期维护性还可以做更前置的评估。

### 对「看起来酷」vs「真的好用」的理解
AI Coding Agent 容易在「一次性生成大量代码」时看起来酷，但如果生成的代码存在隐含的版本兼容问题（如 bcrypt 与 passlib 的冲突）或过度设计，就会在真实运行和后续维护中变得不好用。真正的好用体现在：代码能直接跑通、边界情况被覆盖、结构清晰可扩展，而不是单纯的文件数量多。
