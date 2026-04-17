"""S3: 辩论式决策 — 三 Agent 协作场景."""
from crewai import Agent, Task, Crew, Process

from llm_config import get_llm

llm = get_llm()

pro_agent = Agent(
    role="Go 语言倡导者",
    goal="论证在 Agent 工作流引擎场景下 Go 优于 Python",
    backstory=(
        "你是一位有 8 年 Go 经验的后端架构师，"
        "主导过多个高并发系统。对 Go 的并发模型、"
        "性能和部署便利性有深刻理解。"
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

con_agent = Agent(
    role="Python 语言倡导者",
    goal="论证在 Agent 工作流引擎场景下 Python 优于 Go",
    backstory=(
        "你是一位 AI 工程专家，有丰富的 LLM 应用开发经验。"
        "你熟悉 Python 在 AI 生态中的独特优势。"
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

judge_agent = Agent(
    role="技术决策者",
    goal="基于双方论证做出公正、有理有据的技术选型决策",
    backstory=(
        "你是一位 CTO，需要为团队做最终技术选型。"
        "看重实际效果而非理论优势，综合考虑团队现状、"
        "项目需求和长期维护成本。"
    ),
    llm=llm,
    verbose=True,
    allow_delegation=False,
)

SCENARIO = """
场景：为一个 LLM Agent 工作流执行引擎选择主要开发语言。
引擎需求：DAG 任务编排、MCP 工具调用、Docker 沙箱隔离、
LLM API 集成、高并发支持。
"""

pro_task = Task(
    description=f"""
{SCENARIO}

从以下维度论证 Go 的优势：
1. 性能与并发（goroutine vs threading）
2. 部署与运维（单二进制 vs 依赖管理）
3. 类型安全与可维护性
4. 生态适配（Docker SDK、gRPC、HTTP）

也请诚实承认 Go 的劣势，但论证这些劣势可以接受或克服。
""",
    expected_output="结构化技术论证，按维度组织，含数据和案例",
    agent=pro_agent,
)

con_task = Task(
    description=f"""
{SCENARIO}

从以下维度论证 Python 的优势：
1. AI/LLM 生态（LangChain、CrewAI、HuggingFace 等）
2. 开发速度与原型能力
3. 团队可招聘性
4. 灵活性与动态能力（插件、DSL）

请针对性反驳 Go 倡导者的核心论点。
也请诚实承认 Python 的劣势。
""",
    expected_output="结构化技术论证 + 针对性反驳",
    agent=con_agent,
)

judge_task = Task(
    description="""
基于双方论证做最终决策：
1. 逐维度对比双方论点说服力（打分 1-5）
2. 指出双方论证中的逻辑漏洞或偏见
3. 给出最终推荐（可以是混合方案）
4. 说明推荐理由和适用条件
5. 决策信心度（1-10）
""",
    expected_output="决策报告：维度对比 + 最终推荐 + 决策理由",
    agent=judge_agent,
)

crew = Crew(
    agents=[pro_agent, con_agent, judge_agent],
    tasks=[pro_task, con_task, judge_task],
    process=Process.sequential,
    verbose=True,
)

if __name__ == "__main__":
    print("=" * 60)
    print("S3: 辩论式决策 — 开始执行")
    print("=" * 60)
    result = crew.kickoff()
    with open("s3_result.md", "w", encoding="utf-8") as f:
        f.write(str(result))
    print(f"\n{'=' * 60}")
    print("S3 完成！结果 → s3_result.md")
    print("=" * 60)
