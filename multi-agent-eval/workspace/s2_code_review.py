"""S2: 代码 Review 流水线 — 三 Agent 协作场景."""
from crewai import Agent, Task, Crew, Process

from llm_config import get_llm

llm = get_llm()

BUGGY_CODE = '''
import hashlib

users_db = {}

def register_user(username, password):
    hashed = hashlib.md5(password.encode()).hexdigest()
    users_db[username] = {"password": hashed, "role": "user"}
    return True

def login(username, password):
    user = users_db.get(username)
    if user:
        hashed = hashlib.md5(password.encode()).hexdigest()
        if user["password"] == hashed:
            return {"token": hashlib.md5(username.encode()).hexdigest()}
    return None

def get_user(username):
    return users_db.get(username)

def delete_user(username):
    if username in users_db:
        del users_db[username]

def update_role(username, new_role):
    if username in users_db:
        users_db[username]["role"] = new_role
'''

reviewer_agent = Agent(
    role="代码审查员",
    goal="发现代码中的安全漏洞、逻辑 bug 和设计问题",
    backstory=(
        "你是一位安全专家，擅长代码审计和漏洞挖掘。"
        "你对 OWASP Top 10 了如指掌。"
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

coder = Agent(
    role="开发者",
    goal="根据 Review 意见修复代码中的所有安全问题和 bug",
    backstory=(
        "你是一个注重安全的后端开发者，"
        "熟悉安全编码实践和常见漏洞修复方案。"
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

fixer = Agent(
    role="修复验证员",
    goal="验证修复后的代码是否真正解决了所有问题，且没有引入新 bug",
    backstory="你是一位 QA 工程师，擅长边界测试和回归验证。",
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

review_task = Task(
    description=f"""
审查以下代码，找出所有安全漏洞、逻辑 bug 和设计问题：

```python
{BUGGY_CODE}
```

对每个问题说明：
1. 问题类型（安全/逻辑/设计）
2. 严重程度（高/中/低）
3. 具体位置和原因
4. 建议修复方案
""",
    expected_output="结构化代码审查报告，含所有问题及修复建议",
    agent=reviewer_agent,
)

fix_task = Task(
    description="""
根据审查报告修复所有问题。要求：
1. 每个修复说明改了什么、为什么
2. 输出完整修复后代码
3. 不引入不必要的新依赖
""",
    expected_output="修复后完整代码 + 每处修改说明",
    agent=coder,
)

verify_task = Task(
    description="""
验证修复后的代码：
1. 审查报告中的每个问题是否都被修复？
2. 修复方案是否正确？有无过度修复或修错？
3. 是否引入了新问题？
4. 给出最终信心评分（1-10）
""",
    expected_output="验证报告：逐条验证结果 + 最终评分",
    agent=fixer,
)

crew = Crew(
    agents=[reviewer_agent, coder, fixer],
    tasks=[review_task, fix_task, verify_task],
    process=Process.sequential,
    verbose=True,
)

if __name__ == "__main__":
    print("=" * 60)
    print("S2: 代码 Review 流水线 — 开始执行")
    print("=" * 60)
    result = crew.kickoff()
    with open("s2_result.md", "w", encoding="utf-8") as f:
        f.write(str(result))
    print(f"\n{'=' * 60}")
    print("S2 完成！结果 → s2_result.md")
    print("=" * 60)
